import matplotlib.pyplot as plt
import matplotlib
from datetime import datetime


# Generate and display forecast plot
def plot_forecast(result: dict, current_stock: int, historical_avg: float, show_plot: bool = True):

    # Create figure with 2 subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

    # Plot 1: Daily Demand Forecast
    days = range(1, len(result['daily_forecast']) + 1)
    bars = ax1.bar(days, result['daily_forecast'], alpha=0.7, color='steelblue', label='Forecasted Demand')
    ax1.axhline(y=historical_avg, color='red', linestyle='--', linewidth=2,
                label=f'Historical Avg ({historical_avg:.1f})')
    ax1.set_xlabel('Days Ahead', fontsize=12)
    ax1.set_ylabel('Demand (units)', fontsize=12)
    ax1.set_title('Daily Demand Forecast', fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # Add value labels on bars
    for i, bar in enumerate(bars[:10]):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2., height + 0.5,
                 f'{int(height)}', ha='center', va='bottom', fontsize=8)

    # Stock Level Projection
    ax2.plot(days, result['stock_levels'], marker='o', linewidth=2, color='green', label='Projected Stock')
    ax2.axhline(y=0, color='red', linestyle='-', linewidth=1, alpha=0.5)
    ax2.axhline(y=current_stock, color='blue', linestyle='--', linewidth=2,
                alpha=0.5, label=f'Initial Stock ({current_stock})')

    # Mark stockout point if applicable
    if result['days_until_stockout'] < len(days):
        ax2.axvline(x=result['days_until_stockout'], color='red', linestyle='--',
                    linewidth=2, label=f'Stockout Day {result["days_until_stockout"]}')
        ax2.scatter(result['days_until_stockout'], 0, color='red', s=100, zorder=5)

    # Fill area for negative stock (would be stockout)
    negative_days = days[:len(result['stock_levels'])]
    negative_stock = [min(0, stock) for stock in result['stock_levels']]
    ax2.fill_between(negative_days, negative_stock, 0, alpha=0.3, color='red', label='Stockout Zone')

    ax2.set_xlabel('Days Ahead', fontsize=12)
    ax2.set_ylabel('Stock Level (units)', fontsize=12)
    ax2.set_title('Stock Level Projection', fontsize=14, fontweight='bold')
    ax2.legend(loc='best')
    ax2.grid(True, alpha=0.3)

    # Add risk level annotation
    risk_colors = {'CRITICAL': 'red', 'HIGH': 'orange', 'MEDIUM': 'yellow', 'LOW': 'green'}
    risk_color = risk_colors.get(result['risk_level'], 'gray')
    ax2.text(0.02, 0.98, f"Risk Level: {result['risk_level']}",
             transform=ax2.transAxes, fontsize=12, fontweight='bold',
             verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor=risk_color, alpha=0.3))

    plt.suptitle(f'Inventory Forecast - {datetime.now().strftime("%Y-%m-%d %H:%M")}',
                 fontsize=16, fontweight='bold')
    plt.tight_layout()

    # Save the plot
    plot_filename = f'forecast_plot_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
    plt.savefig(plot_filename, dpi=100, bbox_inches='tight')
    print(f"\n Plot saved as: {plot_filename}")

    # Show the plot interactively
    if show_plot:
        print(" Displaying plot... Close the plot window to continue.")
        plt.show(block=True)
    else:
        plt.close()

    return plot_filename

# Simplified single-plot version for quick visualization
def plot_single_forecast(daily_forecast, stock_levels, current_stock, historical_avg,
                         days_until_stockout, risk_level):


    fig, ax = plt.subplots(figsize=(12, 6))

    days = range(1, len(daily_forecast) + 1)

    # Plot stock levels
    ax.plot(days, stock_levels, marker='o', linewidth=2, color='green', label='Projected Stock')
    ax.axhline(y=0, color='red', linestyle='-', linewidth=1, alpha=0.5)
    ax.axhline(y=current_stock, color='blue', linestyle='--', linewidth=2,
               alpha=0.5, label=f'Initial Stock ({current_stock})')

    # Mark stockout
    if days_until_stockout < len(days):
        ax.axvline(x=days_until_stockout, color='red', linestyle='--',
                   linewidth=2, label=f'Stockout Day {days_until_stockout}')
        ax.scatter(days_until_stockout, 0, color='red', s=100, zorder=5)

    ax.set_xlabel('Days Ahead', fontsize=12)
    ax.set_ylabel('Stock Level (units)', fontsize=12)
    ax.set_title('Inventory Stock Level Projection', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Add risk level annotation
    risk_colors = {'CRITICAL': 'red', 'HIGH': 'orange', 'MEDIUM': 'yellow', 'LOW': 'green'}
    risk_color = risk_colors.get(risk_level, 'gray')
    ax.text(0.02, 0.98, f"Risk Level: {risk_level}",
            transform=ax.transAxes, fontsize=12, fontweight='bold',
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor=risk_color, alpha=0.3))

    plt.tight_layout()

    plot_filename = f'stock_forecast_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
    plt.savefig(plot_filename, dpi=100, bbox_inches='tight')
    plt.show(block=True)

    return plot_filename