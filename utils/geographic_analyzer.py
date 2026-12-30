# utils/geographic_analyzer.py
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from dash import html
import dash_table
import us  # For state abbreviations
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import time


class GeographicAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
        self.original_df = df.copy()
        self.geo_data = None
        self.animation_frames = None
        self.city_coordinates = {}

        # Disable network geocoding by default to avoid long callbacks when switching tabs
        self.enable_geocoding = False

        # US City to coordinates mapping (common airports)
        self.us_airports = {
            # Major US Airports
            'ATL': (33.6407, -84.4277),  # Atlanta
            'LAX': (33.9416, -118.4085),  # Los Angeles
            'ORD': (41.9742, -87.9073),  # Chicago O'Hare
            'DFW': (32.8998, -97.0403),  # Dallas/Fort Worth
            'DEN': (39.8561, -104.6737),  # Denver
            'JFK': (40.6413, -73.7781),  # New York JFK
            'SFO': (37.6213, -122.3790),  # San Francisco
            'LAS': (36.0840, -115.1537),  # Las Vegas
            'SEA': (47.4502, -122.3088),  # Seattle
            'MCO': (28.4312, -81.3081),  # Orlando
            'MIA': (25.7959, -80.2870),  # Miami
            'BOS': (42.3656, -71.0096),  # Boston
            'DTW': (42.2162, -83.3554),  # Detroit
            'PHX': (33.4373, -112.0078),  # Phoenix
            'IAH': (29.9902, -95.3368),  # Houston
            'CLT': (35.2144, -80.9473),  # Charlotte
            'EWR': (40.6895, -74.1745),  # Newark
            'MSP': (44.8848, -93.2223),  # Minneapolis
            'SLC': (40.7899, -111.9791),  # Salt Lake City
            'PHL': (39.8729, -75.2437),  # Philadelphia
            'DCA': (38.8521, -77.0377),  # Washington Reagan
            'SAN': (32.7338, -117.1933),  # San Diego
            'TPA': (27.9755, -82.5332),  # Tampa
            'PDX': (45.5898, -122.5951),  # Portland
            'HNL': (21.3206, -157.9242),  # Honolulu

            # City names
            'New York': (40.7128, -74.0060),
            'Los Angeles': (34.0522, -118.2437),
            'Chicago': (41.8781, -87.6298),
            'Houston': (29.7604, -95.3698),
            'Phoenix': (33.4484, -112.0740),
            'Philadelphia': (39.9526, -75.1652),
            'San Antonio': (29.4241, -98.4936),
            'San Diego': (32.7157, -117.1611),
            'Dallas': (32.7767, -96.7970),
            'San Jose': (37.3382, -121.8863),
            'Austin': (30.2672, -97.7431),
            'Jacksonville': (30.3322, -81.6557),
            'San Francisco': (37.7749, -122.4194),
            'Columbus': (39.9612, -82.9988),
            'Indianapolis': (39.7684, -86.1581),
            'Seattle': (47.6062, -122.3321),
            'Denver': (39.7392, -104.9903),
            'Washington': (38.9072, -77.0369),
            'Boston': (42.3601, -71.0589),
            'Nashville': (36.1627, -86.7816),
        }

    def extract_location_data(self, location_column, delay_column, time_column=None):
        """Extract and prepare geographic data"""
        if location_column not in self.df.columns or delay_column not in self.df.columns:
            return None

        # Create working copy
        df_clean = self.df[[location_column, delay_column]].copy()
        if time_column:
            df_clean[time_column] = self.df[time_column]

        # Clean delay column - convert to numeric, handle missing values
        df_clean[delay_column] = pd.to_numeric(df_clean[delay_column], errors='coerce')
        df_clean = df_clean.dropna(subset=[delay_column, location_column])

        # Group by location
        if time_column:
            # For animation, we need time-based grouping
            df_clean[time_column] = pd.to_datetime(df_clean[time_column], errors='coerce')
            df_clean = df_clean.dropna(subset=[time_column])

            # Extract time components for grouping
            df_clean['year'] = df_clean[time_column].dt.year

            grouped_data = df_clean.groupby([location_column, 'year']).agg({
                delay_column: ['mean', 'count', 'std', 'min', 'max', 'median']
            }).round(2)

            grouped_data.columns = ['_'.join(col).strip() for col in grouped_data.columns]
            grouped_data = grouped_data.reset_index()

            # Create time frames for animation
            years = sorted(grouped_data['year'].unique())
            self.animation_frames = []

            for year in years:
                year_data = grouped_data[grouped_data['year'] == year]
                frame_data = self._prepare_frame_data(year_data, location_column, delay_column)
                self.animation_frames.append({
                    'date': int(year),
                    'data': frame_data,
                    'stats': self._calculate_frame_stats(year_data, delay_column)
                })

            # For overall map, use all data
            overall_data = df_clean.groupby(location_column).agg({
                delay_column: ['mean', 'count', 'std', 'min', 'max', 'median']
            }).round(2)

        else:
            # Static map - group all data
            overall_data = df_clean.groupby(location_column).agg({
                delay_column: ['mean', 'count', 'std', 'min', 'max', 'median']
            }).round(2)

        overall_data.columns = ['_'.join(col).strip() for col in overall_data.columns]
        overall_data = overall_data.reset_index()

        # Reduce geocoding workload: focus on highest-volume locations
        count_col = f'{delay_column}_count'
        if count_col in overall_data.columns:
            overall_data = overall_data.sort_values(by=count_col, ascending=False)
            overall_data = overall_data.head(150)

        # Get coordinates for locations
        overall_data = self._add_coordinates(overall_data, location_column)

        # Filter out locations without coordinates
        overall_data = overall_data.dropna(subset=['lat', 'lon'])

        self.geo_data = overall_data
        return overall_data


    def extract_yearly_arr_dep_by_location(self,
                                          location_column='ORIGIN',
                                          date_column='FL_DATE',
                                          arr_delay_col='ARR_DELAY',
                                          dep_delay_col='DEP_DELAY',
                                          top_n=150,
                                          time_granularity='quarter'):
        """Build time frames where color=avg arrival delay and size=avg departure delay."""
        required = [location_column, date_column, arr_delay_col, dep_delay_col]
        for c in required:
            if c not in self.df.columns:
                return None, None

        df = self.df[required].copy()
        df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
        df = df.dropna(subset=[location_column, date_column])

        df[arr_delay_col] = pd.to_numeric(df[arr_delay_col], errors='coerce')
        df[dep_delay_col] = pd.to_numeric(df[dep_delay_col], errors='coerce')
        df = df.dropna(subset=[arr_delay_col, dep_delay_col])

        # Build time buckets
        if time_granularity == 'day':
            df['time_bucket'] = df[date_column].dt.date.astype(str)
            df['time_bucket_sort'] = df[date_column].dt.normalize()
        else:
            # Default: quarter
            q = df[date_column].dt.to_period('Q')
            df['time_bucket'] = q.astype(str)
            df['time_bucket_sort'] = q.dt.start_time

        # If using city columns and the corresponding airport code exists, derive lat/lon from airport code
        airport_col = None
        if location_column == 'ORIGIN_CITY' and 'ORIGIN' in self.df.columns:
            airport_col = 'ORIGIN'
        elif location_column == 'DEST_CITY' and 'DEST' in self.df.columns:
            airport_col = 'DEST'

        if airport_col is not None:
            df[airport_col] = self.df.loc[df.index, airport_col].astype(str)
            df['lat'] = df[airport_col].str.upper().map(lambda c: self.us_airports.get(c, (np.nan, np.nan))[0])
            df['lon'] = df[airport_col].str.upper().map(lambda c: self.us_airports.get(c, (np.nan, np.nan))[1])

            grouped = df.groupby([location_column, 'time_bucket', 'time_bucket_sort']).agg(
                **{
                    f'{arr_delay_col}_mean': (arr_delay_col, 'mean'),
                    f'{dep_delay_col}_mean': (dep_delay_col, 'mean'),
                    'flights_count': (arr_delay_col, 'count'),
                    'lat': ('lat', 'mean'),
                    'lon': ('lon', 'mean'),
                }
            ).round(2).reset_index()
        else:
            grouped = df.groupby([location_column, 'time_bucket', 'time_bucket_sort']).agg(
                **{
                    f'{arr_delay_col}_mean': (arr_delay_col, 'mean'),
                    f'{dep_delay_col}_mean': (dep_delay_col, 'mean'),
                    'flights_count': (arr_delay_col, 'count'),
                }
            ).round(2).reset_index()

        if grouped.empty:
            return None, None

        # Limit to top N locations overall by flight volume to keep maps readable
        top_locations = (
            grouped.groupby(location_column)['flights_count']
            .sum()
            .sort_values(ascending=False)
            .head(top_n)
            .index
        )
        grouped = grouped[grouped[location_column].isin(top_locations)]

        buckets = (
            grouped[['time_bucket', 'time_bucket_sort']]
            .drop_duplicates()
            .sort_values('time_bucket_sort')
        )
        frames = []
        for _, b in buckets.iterrows():
            bucket = b['time_bucket']
            frame_df = grouped[grouped['time_bucket'] == bucket].copy()
            if 'lat' not in frame_df.columns or 'lon' not in frame_df.columns:
                frame_df = self._add_coordinates(frame_df, location_column)
            frame_df = frame_df.dropna(subset=['lat', 'lon'])
            frames.append({
                'date': str(bucket),
                'data': frame_df,
                'stats': {
                    'n_locations': int(len(frame_df)),
                    'avg_arr_delay': float(frame_df[f'{arr_delay_col}_mean'].mean()) if len(frame_df) else 0.0,
                    'avg_dep_delay': float(frame_df[f'{dep_delay_col}_mean'].mean()) if len(frame_df) else 0.0,
                    'total_flights': int(frame_df['flights_count'].sum()) if len(frame_df) else 0,
                }
            })

        # Overall (all years) aggregation for the details table + overall stats
        if airport_col is not None:
            overall = df.groupby(location_column).agg(
                **{
                    f'{arr_delay_col}_mean': (arr_delay_col, 'mean'),
                    f'{dep_delay_col}_mean': (dep_delay_col, 'mean'),
                    'flights_count': (arr_delay_col, 'count'),
                    'lat': ('lat', 'mean'),
                    'lon': ('lon', 'mean'),
                }
            ).round(2).reset_index()
        else:
            overall = df.groupby(location_column).agg(
                **{
                    f'{arr_delay_col}_mean': (arr_delay_col, 'mean'),
                    f'{dep_delay_col}_mean': (dep_delay_col, 'mean'),
                    'flights_count': (arr_delay_col, 'count'),
                }
            ).round(2).reset_index()
        overall = overall[overall[location_column].isin(top_locations)]
        if 'lat' not in overall.columns or 'lon' not in overall.columns:
            overall = self._add_coordinates(overall, location_column)
        overall = overall.dropna(subset=['lat', 'lon'])

        self.geo_data = overall
        self.animation_frames = frames
        return overall, frames

    def _prepare_frame_data(self, frame_df, location_column, delay_column):
        """Prepare data for a single animation frame"""
        frame_data = frame_df.copy()
        # The frame date is stored separately in the frame object; keep only per-location metrics
        if 'date' in frame_data.columns:
            frame_data = frame_data.drop(columns=['date'])
        frame_data = self._add_coordinates(frame_data, location_column)
        return frame_data.dropna(subset=['lat', 'lon'])

    def _calculate_frame_stats(self, frame_df, delay_column):
        """Calculate statistics for a frame"""
        return {
            'n_locations': len(frame_df),
            'avg_delay': frame_df[f'{delay_column}_mean'].mean(),
            'total_flights': frame_df[f'{delay_column}_count'].sum(),
            'max_delay': frame_df[f'{delay_column}_max'].max(),
            'min_delay': frame_df[f'{delay_column}_min'].min()
        }

    def _add_coordinates(self, df, location_column):
        """Add latitude and longitude coordinates to dataframe"""
        df = df.copy()
        df['lat'] = np.nan
        df['lon'] = np.nan

        geolocator = None

        for idx, row in df.iterrows():
            raw_location = str(row[location_column]).strip()
            raw_city = raw_location.split(',')[0].strip() if ',' in raw_location else raw_location
            location_upper = raw_location.upper()
            city_title = raw_city.title()

            # 1) Direct lookup (airport code or known city key)
            if raw_location in self.us_airports:
                df.at[idx, 'lat'] = self.us_airports[raw_location][0]
                df.at[idx, 'lon'] = self.us_airports[raw_location][1]
            elif raw_city in self.us_airports:
                df.at[idx, 'lat'] = self.us_airports[raw_city][0]
                df.at[idx, 'lon'] = self.us_airports[raw_city][1]
            elif city_title in self.us_airports:
                df.at[idx, 'lat'] = self.us_airports[city_title][0]
                df.at[idx, 'lon'] = self.us_airports[city_title][1]
            elif location_upper in self.us_airports:
                df.at[idx, 'lat'] = self.us_airports[location_upper][0]
                df.at[idx, 'lon'] = self.us_airports[location_upper][1]

            # 2) Airport code fallback
            elif len(location_upper) == 3 and location_upper.isalpha() and location_upper in self.us_airports:
                df.at[idx, 'lat'] = self.us_airports[location_upper][0]
                df.at[idx, 'lon'] = self.us_airports[location_upper][1]

            # Fallback: geocode city strings like "Fort Lauderdale, FL" (disabled by default)
            if pd.isna(df.at[idx, 'lat']) or pd.isna(df.at[idx, 'lon']):
                if not self.enable_geocoding:
                    continue
                if raw_location in self.city_coordinates:
                    coords = self.city_coordinates[raw_location]
                    if coords:
                        df.at[idx, 'lat'] = coords[0]
                        df.at[idx, 'lon'] = coords[1]
                else:
                    try:
                        if geolocator is None:
                            geolocator = Nominatim(user_agent="flight_delay_dashboard")

                        # Normalize query
                        query = raw_location
                        if ',' in query:
                            query = f"{query}, USA"
                        else:
                            query = f"{query}, USA"

                        geo = geolocator.geocode(query, timeout=10)
                        if geo:
                            coords = (geo.latitude, geo.longitude)
                        else:
                            coords = None

                        self.city_coordinates[raw_location] = coords
                        if coords:
                            df.at[idx, 'lat'] = coords[0]
                            df.at[idx, 'lon'] = coords[1]
                    except GeocoderTimedOut:
                        self.city_coordinates[raw_location] = None
                    except Exception:
                        self.city_coordinates[raw_location] = None

        return df

    def create_static_map(self, data, map_type='bubble', bubble_scale=1,
                          show_names=True, log_scale=False, aggregate_state=False,
                          scale=None):
        """Create static US map visualization"""
        if data is None or len(data) == 0:
            return go.Figure()

        # For Tab 7 fixed design, prefer ARR/DEP delay columns if available
        arr_col = 'ARR_DELAY_mean' if 'ARR_DELAY_mean' in data.columns else None
        dep_col = 'DEP_DELAY_mean' if 'DEP_DELAY_mean' in data.columns else None
        count_col = 'flights_count' if 'flights_count' in data.columns else None

        mean_col = arr_col or next((c for c in data.columns if str(c).endswith('_mean')), None)
        size_col = dep_col or mean_col
        if count_col is None:
            count_col = next((c for c in data.columns if str(c).endswith('_count')), None)
        if mean_col is None:
            candidate_cols = [
                c for c in data.columns
                if c not in ['lat', 'lon'] and pd.api.types.is_numeric_dtype(data[c])
            ]
            mean_col = candidate_cols[0] if candidate_cols else data.columns[1]
        if count_col is None:
            candidate_cols = [
                c for c in data.columns
                if c not in ['lat', 'lon', mean_col] and pd.api.types.is_numeric_dtype(data[c])
            ]
            count_col = candidate_cols[0] if candidate_cols else mean_col

        # Ensure required columns are numeric and non-null to avoid Plotly NaN path errors
        data = data.copy()
        for c in ['lat', 'lon', mean_col, size_col, count_col]:
            if c in data.columns:
                data[c] = pd.to_numeric(data[c], errors='coerce')
        data = data.dropna(subset=['lat', 'lon', mean_col, size_col])
        if len(data) == 0:
            return go.Figure()

        fig = go.Figure()

        # Prepare data based on map type
        if map_type == 'bubble':
            # Bubble map
            sizes = data[size_col]
            if log_scale:
                sizes = np.log1p(sizes)

            # Normalize sizes for visualization
            if scale and isinstance(scale, dict) and scale.get('dep_max_abs') is not None:
                max_size = float(scale['dep_max_abs']) if float(scale['dep_max_abs']) > 0 else 1
            else:
                max_size = float(sizes.abs().max()) if float(sizes.abs().max()) > 0 else 1
            sizes_normalized = (sizes / max_size * 50 * bubble_scale).clip(5, 100)

            cmin = None
            cmax = None
            if scale and isinstance(scale, dict):
                if scale.get('arr_min') is not None:
                    cmin = float(scale['arr_min'])
                if scale.get('arr_max') is not None:
                    cmax = float(scale['arr_max'])

            fig.add_trace(go.Scattergeo(
                lon=data['lon'],
                lat=data['lat'],
                text=data[data.columns[0]].astype(str)
                     + '<br>Avg ARR Delay: ' + data[mean_col].round(2).astype(str)
                     + ' min<br>Avg DEP Delay: ' + data[size_col].round(2).astype(str)
                     + ' min<br>Flights: ' + data[count_col].astype(str),
                mode='markers',
                marker=dict(
                    size=sizes_normalized,
                    color=data[mean_col],
                    colorscale='RdYlBu_r',
                    cmin=cmin,
                    cmax=cmax,
                    colorbar=dict(title="Avg ARR Delay (min)"),
                    line=dict(color='black', width=1),
                    sizemode='area',
                    sizeref=2. * max(sizes_normalized) / (100. ** 2),
                    opacity=0.7
                ),
                name='Airports'
            ))

        elif map_type == 'choropleth':
            # Choropleth map (would need state data)
            # For now, using bubble as fallback
            return self.create_static_map(data, 'bubble', bubble_scale, show_names, log_scale)

        elif map_type == 'heat':
            # Heat map
            fig.add_trace(go.Densitymapbox(
                lat=data['lat'],
                lon=data['lon'],
                z=data.iloc[:, 1],
                radius=20,
                colorscale='RdYlBu_r',
                colorbar=dict(title="Delay Intensity"),
                opacity=0.7
            ))

            fig.update_layout(
                mapbox_style="stamen-terrain",
                mapbox_center={"lat": 39.8283, "lon": -98.5795},
                mapbox_zoom=3
            )

            return fig

        elif map_type == 'scatter':
            # Scatter map
            fig.add_trace(go.Scattergeo(
                lon=data['lon'],
                lat=data['lat'],
                text=data[data.columns[0]],
                mode='markers+text' if show_names else 'markers',
                marker=dict(
                    size=10,
                    color=data[mean_col],
                    colorscale='RdYlBu_r',
                    colorbar=dict(title="Avg Delay (min)"),
                    line=dict(color='black', width=1),
                    opacity=0.8
                ),
                textposition="top center",
                name='Airports'
            ))

        # Add city names if requested
        if show_names and map_type != 'scatter':
            fig.add_trace(go.Scattergeo(
                lon=data['lon'],
                lat=data['lat'],
                text=data[data.columns[0]],
                mode='text',
                textfont=dict(size=10, color='black'),
                showlegend=False
            ))

        # Update layout for US map
        fig.update_layout(
            title='US Flight Delays - Average Delay by Airport',
            title_font_size=20,
            title_x=0.5,
            height=600,
            geo=dict(
                scope='usa',
                projection=go.layout.geo.Projection(type='albers usa'),
                showland=True,
                landcolor='rgb(243, 243, 243)',
                countrycolor='rgb(204, 204, 204)',
                coastlinecolor='rgb(204, 204, 204)',
                lakecolor='rgb(255, 255, 255)',
                showsubunits=True,
                subunitcolor='rgb(204, 204, 204)',
                showlakes=True,
                showrivers=False,
                showocean=True,
                oceancolor='rgb(222, 243, 246)',
                bgcolor='rgba(255, 255, 255, 0)'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True,
            hovermode='closest'
        )

        # Add annotation for data summary
        avg_delay = data[mean_col].mean()
        total_flights = data[count_col].sum()

        fig.add_annotation(
            x=0.02, y=0.98,
            xref="paper", yref="paper",
            text=f"Avg Delay: {avg_delay:.1f} min<br>Total Flights: {total_flights:,}",
            showarrow=False,
            align="left",
            bgcolor="white",
            opacity=0.8,
            font=dict(size=12)
        )

        return fig

    def create_animated_map(self, frames, frame_index=0, map_type='bubble',
                            bubble_scale=1, show_names=True, scale=None):
        """Create animated map with current frame"""
        if not frames or frame_index >= len(frames):
            return go.Figure()

        frame_data = frames[frame_index]['data']
        frame_stats = frames[frame_index]['stats']

        # Frames coming from dcc.Store may have been JSON-serialized
        if isinstance(frame_data, list):
            frame_data = pd.DataFrame(frame_data)

        # Coerce coordinates to numeric and drop invalid rows
        if 'lat' in frame_data.columns:
            frame_data['lat'] = pd.to_numeric(frame_data['lat'], errors='coerce')
        if 'lon' in frame_data.columns:
            frame_data['lon'] = pd.to_numeric(frame_data['lon'], errors='coerce')
        frame_data = frame_data.dropna(subset=['lat', 'lon'])

        if len(frame_data) == 0:
            return go.Figure()

        # Create map for current frame
        fig = self.create_static_map(frame_data, map_type, bubble_scale, show_names, scale=scale)

        # Update title with frame info
        current_date = frames[frame_index].get('date')
        avg_arr = frame_stats.get('avg_arr_delay', frame_stats.get('avg_delay', 0.0))
        avg_dep = frame_stats.get('avg_dep_delay', 0.0)
        fig.update_layout(
            title=f"US Flight Delays - {current_date}<br>"
                  f"Locations: {frame_stats.get('n_locations', 0)} | "
                  f"Avg ARR: {avg_arr:.1f} min | Avg DEP: {avg_dep:.1f} min"
        )

        # Add frame counter
        fig.add_annotation(
            x=0.98, y=0.02,
            xref="paper", yref="paper",
            text=f"Frame: {frame_index + 1}/{len(frames)}",
            showarrow=False,
            align="right",
            bgcolor="white",
            opacity=0.8,
            font=dict(size=12)
        )

        return fig

    def get_map_statistics(self, data, frames=None):
        """Generate statistics HTML for map"""
        if data is None or len(data) == 0:
            return html.Div("No data available for statistics.", className="alert alert-info")

        stats_html = []

        arr_col = 'ARR_DELAY_mean' if 'ARR_DELAY_mean' in data.columns else None
        dep_col = 'DEP_DELAY_mean' if 'DEP_DELAY_mean' in data.columns else None
        count_col = 'flights_count' if 'flights_count' in data.columns else None

        mean_col = arr_col or next((c for c in data.columns if str(c).endswith('_mean')), None)
        if count_col is None:
            count_col = next((c for c in data.columns if str(c).endswith('_count')), None)

        mean_series = pd.to_numeric(data[mean_col], errors='coerce') if mean_col in data.columns else pd.Series(dtype=float)
        count_series = pd.to_numeric(data[count_col], errors='coerce') if count_col in data.columns else pd.Series(dtype=float)

        avg_delay = float(mean_series.mean()) if len(mean_series) else 0.0
        total_flights = int(count_series.sum()) if len(count_series) else 0
        n_locations = int(len(data))
        max_delay = float(mean_series.max()) if len(mean_series) else 0.0
        min_delay = float(mean_series.min()) if len(mean_series) else 0.0
        std_delay = float(mean_series.std()) if len(mean_series) else 0.0

        stats_html.extend([
            html.H6("Overall Statistics", className="mb-2"),
            html.Ul([
                html.Li(f"Number of Locations: {n_locations:,}"),
                html.Li(f"Total Flights Analyzed: {total_flights:,}"),
                html.Li(f"Average Delay: {avg_delay:.1f} minutes"),
                html.Li(f"Maximum Delay: {max_delay:.1f} minutes"),
                html.Li(f"Minimum Delay: {min_delay:.1f} minutes"),
                html.Li(f"Delay Standard Deviation: {std_delay:.1f} minutes"),
            ]),
        ])

        # Top 5 worst delays
        if mean_col and mean_col in data.columns:
            top_delays = data.nlargest(5, mean_col)
        else:
            top_delays = data.head(5)
        stats_html.extend([
            html.H6("Top 5 Worst Delays", className="mt-3 mb-2"),
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Location"),
                    html.Th("Avg Delay (min)"),
                    html.Th("Flights")
                ])),
                html.Tbody([
                    html.Tr([
                        html.Td(row[0]),
                        html.Td(f"{row[1]:.1f}"),
                        html.Td(f"{int(row[2]):,}")
                    ]) for _, row in top_delays.iterrows()
                ])
            ], className="table table-sm"),
        ])

        # Animation statistics if available
        if frames:
            stats_html.extend([
                html.H6("Animation Statistics", className="mt-3 mb-2"),
                html.Ul([
                    html.Li(f"Total Frames: {len(frames)}"),
                    html.Li(f"Date Range: {frames[0]['date']} to {frames[-1]['date']}"),
                    html.Li(f"Average locations per frame: {np.mean([f['stats']['n_locations'] for f in frames]):.0f}"),
                ]),
            ])

        return html.Div(stats_html)

    def get_city_details_table(self, data):
        """Generate HTML table with city/airport details"""
        if data is None or len(data) == 0:
            return html.Div("No city data available.", className="alert alert-info")

        # Sort by delay (descending)
        sorted_data = data.sort_values(by=data.columns[1], ascending=False)

        # Create table data
        table_data = []
        for _, row in sorted_data.iterrows():
            table_data.append({
                'Location': row[0],
                'Avg Delay (min)': f"{row[1]:.1f}",
                'Flights': f"{int(row[2]):,}",
                'Std Dev': f"{row[3]:.1f}" if len(row) > 3 else "N/A",
                'Min Delay': f"{row[4]:.1f}" if len(row) > 4 else "N/A",
                'Max Delay': f"{row[5]:.1f}" if len(row) > 5 else "N/A",
                'Latitude': f"{row['lat']:.4f}" if 'lat' in row else "N/A",
                'Longitude': f"{row['lon']:.4f}" if 'lon' in row else "N/A"
            })

        # Create DataTable
        columns = [
            {"name": "Location", "id": "Location"},
            {"name": "Avg Delay (min)", "id": "Avg Delay (min)"},
            {"name": "Flights", "id": "Flights"},
            {"name": "Std Dev", "id": "Std Dev"},
            {"name": "Min Delay", "id": "Min Delay"},
            {"name": "Max Delay", "id": "Max Delay"},
            {"name": "Latitude", "id": "Latitude"},
            {"name": "Longitude", "id": "Longitude"},
        ]

        # Apply conditional formatting for delays
        style_data_conditional = [
            {
                'if': {
                    'filter_query': '{Avg Delay (min)} >= 60',
                    'column_id': 'Avg Delay (min)'
                },
                'backgroundColor': '#f8d7da',
                'color': '#721c24'
            },
            {
                'if': {
                    'filter_query': '{Avg Delay (min)} >= 30 && {Avg Delay (min)} < 60',
                    'column_id': 'Avg Delay (min)'
                },
                'backgroundColor': '#fff3cd',
                'color': '#856404'
            },
            {
                'if': {
                    'filter_query': '{Avg Delay (min)} < 15',
                    'column_id': 'Avg Delay (min)'
                },
                'backgroundColor': '#d4edda',
                'color': '#155724'
            }
        ]

        return dash_table.DataTable(
            id='city-details-datatable',
            columns=columns,
            data=table_data,
            page_size=10,
            style_table={'overflowX': 'auto'},
            style_header={
                'backgroundColor': 'rgb(240, 240, 240)',
                'fontWeight': 'bold',
                'textAlign': 'center'
            },
            style_cell={
                'textAlign': 'center',
                'padding': '8px'
            },
            style_data_conditional=style_data_conditional,
            sort_action="native",
            filter_action="native",
            sort_by=[{'column_id': 'Avg Delay (min)', 'direction': 'desc'}]
        )

    def reset(self):
        """Reset to original data"""
        self.df = self.original_df.copy()
        self.geo_data = None
        self.animation_frames = None
        return self.df