# utils/pca_analyzer.py
import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
import plotly.graph_objects as go
import plotly.express as px
from dash import html
import dash_table


class PCAAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
        self.original_df = df.copy()
        self.pca_results = None
        self.scaler = None
        self.imputer = None

    def preprocess_data(self, columns, normalize=True, handle_missing=True, remove_outliers=False,
                        outlier_threshold=1.5):
        """Preprocess data for PCA"""
        if not columns:
            return None

        # Select only the specified columns
        data = self.df[columns].copy()

        # Handle missing values
        if handle_missing:
            self.imputer = SimpleImputer(strategy='mean')
            data_imputed = self.imputer.fit_transform(data)
            data = pd.DataFrame(data_imputed, columns=columns, index=data.index)

        # Remove outliers using IQR method
        if remove_outliers:
            outlier_mask = pd.Series(False, index=data.index)
            for col in columns:
                if col in data.columns and pd.api.types.is_numeric_dtype(data[col]):
                    Q1 = data[col].quantile(0.25)
                    Q3 = data[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - outlier_threshold * IQR
                    upper_bound = Q3 + outlier_threshold * IQR
                    col_outliers = (data[col] < lower_bound) | (data[col] > upper_bound)
                    outlier_mask = outlier_mask | col_outliers

            # Keep only non-outlier rows
            data = data[~outlier_mask]

        # Normalize/Standardize data
        if normalize:
            self.scaler = StandardScaler()
            data_scaled = self.scaler.fit_transform(data)
            data = pd.DataFrame(data_scaled, columns=columns, index=data.index)

        return data

    def perform_pca(self, columns, n_components=2, **preprocessing_kwargs):
        """Perform PCA analysis"""
        # Preprocess data
        processed_data = self.preprocess_data(columns, **preprocessing_kwargs)

        if processed_data is None or len(processed_data) == 0:
            return None

        # Perform PCA
        pca = PCA(n_components=n_components)
        pca_components = pca.fit_transform(processed_data)

        # Store results
        self.pca_results = {
            'components': pca_components,
            'explained_variance': pca.explained_variance_ratio_,
            'explained_variance_cumulative': np.cumsum(pca.explained_variance_ratio_),
            'loadings': pca.components_,
            'feature_names': columns,
            'processed_data': processed_data,
            'pca_model': pca,
            'n_components': n_components,
            'total_variance_explained': np.sum(pca.explained_variance_ratio_)
        }

        return self.pca_results

    def restore_pca_results(self, stored_results):
        """Restore PCA results from stored data to avoid re-computation"""
        try:
            # Convert stored data back to proper formats
            if 'components' in stored_results and stored_results['components']:
                components_array = np.array(stored_results['components'])
            else:
                return False
                
            if 'explained_variance' in stored_results and stored_results['explained_variance']:
                explained_variance = np.array(stored_results['explained_variance'])
            else:
                return False
                
            if 'loadings' in stored_results and stored_results['loadings']:
                loadings_array = np.array(stored_results['loadings'])
            else:
                return False
                
            # Restore the results
            self.pca_results = {
                'components': components_array,
                'explained_variance': explained_variance,
                'explained_variance_cumulative': np.cumsum(explained_variance),
                'loadings': loadings_array,
                'feature_names': stored_results.get('selected_cols', []),
                'processed_data': None,  # Not needed for visualization
                'pca_model': None,  # Not needed for visualization
                'n_components': stored_results.get('n_components', 2),
                'total_variance_explained': stored_results.get('total_variance', 0)
            }
            
            return True
            
        except Exception as e:
            print(f"Error restoring PCA results: {e}")
            return False

    def get_variance_summary_html(self):
        """Generate HTML for variance explained summary"""
        if self.pca_results is None:
            return html.Div("No PCA results available. Run PCA first.", className="alert alert-info")

        explained_variance = self.pca_results['explained_variance']
        cumulative_variance = self.pca_results['explained_variance_cumulative']
        n_components = self.pca_results['n_components']
        total_variance = self.pca_results['total_variance_explained']

        # Create summary cards
        cards = []
        for i in range(n_components):
            variance_pct = explained_variance[i] * 100
            cards.append(
                html.Div([
                    html.H6(f"PC{i + 1}", className="card-title text-center"),
                    html.H4(f"{variance_pct:.1f}%", className="card-text text-center text-primary"),
                    html.P(f"Cumulative: {cumulative_variance[i] * 100:.1f}%",
                           className="text-muted text-center small")
                ], className="card p-3 m-1")
            )

        return html.Div([
            html.H6("EXPLAINED VARIANCE", className="mb-3 text-center fw-bold"),
            html.Div(cards, className="d-flex flex-wrap justify-content-center mb-3"),
            html.Div([
                html.H5(f"TOTAL EXPLAINED: {total_variance * 100:.1f}%",
                        className="text-center text-success")
            ], className="alert alert-success")
        ])

    def get_components_table(self):
        """Generate HTML table for PCA loadings"""
        if self.pca_results is None:
            return html.Div("No PCA results available.", className="alert alert-info")

        loadings = self.pca_results['loadings']
        feature_names = self.pca_results['feature_names']
        n_components = self.pca_results['n_components']

        # Create table data
        table_data = []
        for i, feature in enumerate(feature_names):
            row = {'FEATURE': feature}
            for j in range(n_components):
                row[f'PC{j + 1}'] = f"{loadings[j, i]:.4f}"
            table_data.append(row)

        # Create columns
        columns = [{"name": "FEATURE", "id": "FEATURE"}]
        for j in range(n_components):
            columns.append({"name": f"PC{j + 1}", "id": f"PC{j + 1}"})

        return dash_table.DataTable(
            id='pca-loadings-table',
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
            sort_action="native",
            filter_action="native"
        )

    def create_scatter_plot(self):
        """Create PCA scatter plot"""
        if self.pca_results is None:
            return go.Figure()

        components = self.pca_results['components']
        explained_variance = self.pca_results['explained_variance']

        # Create dataframe for plotting
        plot_df = pd.DataFrame({
            'PC1': components[:, 0],
            'PC2': components[:, 1],
            'Index': range(len(components))
        })

        # Create scatter plot
        fig = px.scatter(
            plot_df, x='PC1', y='PC2',
            title=f"PCA Scatter Plot (PC1: {explained_variance[0] * 100:.1f}%, PC2: {explained_variance[1] * 100:.1f}%)",
            hover_data=['Index'],
            color_discrete_sequence=['blue']
        )

        fig.update_layout(
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )

        fig.update_xaxes(title_text=f"PC1 ({explained_variance[0] * 100:.1f}% variance)")
        fig.update_yaxes(title_text=f"PC2 ({explained_variance[1] * 100:.1f}% variance)")

        # Add center lines
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        fig.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)

        return fig

    def create_biplot(self):
        """Create PCA biplot (scatter + loadings)"""
        if self.pca_results is None:
            return go.Figure()

        components = self.pca_results['components']
        loadings = self.pca_results['loadings']
        feature_names = self.pca_results['feature_names']
        explained_variance = self.pca_results['explained_variance']

        # Create figure with secondary axis for loadings
        fig = go.Figure()

        # Add scatter plot
        fig.add_trace(go.Scatter(
            x=components[:, 0],
            y=components[:, 1],
            mode='markers',
            name='Samples',
            marker=dict(color='blue', size=8, opacity=0.6)
        ))

        # Add loadings as vectors
        scale_factor = 5  # Scale factor for loadings visibility
        for i, feature in enumerate(feature_names):
            fig.add_trace(go.Scatter(
                x=[0, loadings[0, i] * scale_factor],
                y=[0, loadings[1, i] * scale_factor],
                mode='lines+text',
                name=feature,
                line=dict(color='red', width=2),
                text=['', feature],
                textposition='top center',
                showlegend=False
            ))

        fig.update_layout(
            title=f"PCA Biplot (PC1: {explained_variance[0] * 100:.1f}%, PC2: {explained_variance[1] * 100:.1f}%)",
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )

        fig.update_xaxes(title_text=f"PC1 ({explained_variance[0] * 100:.1f}% variance)")
        fig.update_yaxes(title_text=f"PC2 ({explained_variance[1] * 100:.1f}% variance)")

        # Add center lines
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        fig.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)

        return fig

    def create_scree_plot(self):
        """Create scree plot for explained variance"""
        if self.pca_results is None:
            return go.Figure()

        explained_variance = self.pca_results['explained_variance']
        cumulative_variance = self.pca_results['explained_variance_cumulative']
        n_components = self.pca_results['n_components']

        # Create scree plot
        fig = go.Figure()

        # Individual explained variance
        fig.add_trace(go.Bar(
            x=[f'PC{i + 1}' for i in range(n_components)],
            y=explained_variance * 100,
            name='Individual',
            marker_color='blue',
            text=[f'{v * 100:.1f}%' for v in explained_variance],
            textposition='auto'
        ))

        # Cumulative explained variance
        fig.add_trace(go.Scatter(
            x=[f'PC{i + 1}' for i in range(n_components)],
            y=cumulative_variance * 100,
            name='Cumulative',
            mode='lines+markers',
            line=dict(color='red', width=3),
            marker=dict(size=10)
        ))

        fig.update_layout(
            title="Scree Plot - Explained Variance",
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True,
            barmode='group'
        )

        fig.update_xaxes(title_text="Principal Components")
        fig.update_yaxes(title_text="Variance Explained (%)")

        # Add 80% threshold line
        fig.add_hline(y=80, line_dash="dash", line_color="green",
                      annotation_text="80% Threshold", opacity=0.5)

        return fig

    def create_loadings_plot(self):
        """Create heatmap of PCA loadings"""
        if self.pca_results is None:
            return go.Figure()

        loadings = self.pca_results['loadings']
        feature_names = self.pca_results['feature_names']
        n_components = self.pca_results['n_components']

        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=loadings[:n_components, :],
            x=feature_names,
            y=[f'PC{i + 1}' for i in range(n_components)],
            colorscale='RdBu',
            zmid=0,
            text=np.round(loadings[:n_components, :], 3),
            texttemplate='%{text}',
            textfont={"size": 10},
            colorbar=dict(title="Loading")
        ))

        fig.update_layout(
            title="PCA Loadings Heatmap",
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Features",
            yaxis_title="Principal Components"
        )

        return fig

    def reset(self):
        """Reset to original data"""
        self.df = self.original_df.copy()
        self.pca_results = None
        self.scaler = None
        self.imputer = None
        return self.df