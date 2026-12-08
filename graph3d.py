import plotly.graph_objects as go
import numpy as np

def make_3d_surface(mode="3D"):
    """Create 3D inflation surface: X=time, Y=indicator, Z=level."""
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    indicators = ["CPI", "Core CPI", "PPI", "Core PPI", "GDP"]

    # Simulated 2026 trend data (will be replaced with real API data)
    np.random.seed(42)
    z = np.array([
        [3.5, 3.6, 3.7, 3.6, 3.5, 3.4, 3.5, 3.6, 3.7, 3.7, 3.7, 3.7],
        [2.5, 2.6, 2.7, 2.6, 2.5, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.9],
        [4.8, 5.0, 5.1, 5.0, 4.9, 4.8, 5.0, 5.1, 5.2, 5.2, 5.2, 5.2],
        [3.0, 3.1, 3.2, 3.1, 3.0, 2.9, 3.0, 3.1, 3.1, 3.1, 3.1, 3.1],
        [0.2, 0.3, 0.4, 0.3, 0.2, 0.1, 0.2, 0.3, 0.4, 0.4, 0.4, 0.4],
    ])

    x, y = np.meshgrid(range(len(months)), range(len(indicators)))

    fig = go.Figure(data=[go.Surface(
        z=z, x=x, y=y,
        colorscale=[[0, "#00d4ff"], [0.5, "#a855f7"], [1, "#f43f5e"]],
        showscale=True,
        colorbar=dict(title="کچه (%)", tickfont=dict(size=10)),
    )])

    fig.update_layout(
        scene=dict(
            xaxis=dict(title="وقت", ticktext=months, tickvals=list(range(12))),
            yaxis=dict(title="شاخص", ticktext=indicators, tickvals=list(range(5))),
            zaxis=dict(title="کچه (%)"),
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="#0D1117",
        plot_bgcolor="#0D1117",
        font=dict(color="#E6EDF3"),
    )

    if mode == "2D":
        fig2 = go.Figure()
        for i, ind in enumerate(indicators):
            fig2.add_trace(go.Scatter(
                x=list(range(12)), y=z[i].tolist(),
                name=ind, line=dict(width=2),
            ))
        fig2.update_layout(
            xaxis=dict(title="میاشت", ticktext=months, tickvals=list(range(12))),
            yaxis=dict(title="کچه (%)"),
            paper_bgcolor="#0D1117",
            plot_bgcolor="#161B22",
            font=dict(color="#E6EDF3"),
            legend=dict(bgcolor="#161B22"),
        )
        return fig2

    return fig
