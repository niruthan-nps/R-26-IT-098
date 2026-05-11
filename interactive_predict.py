from prediction import RoutePredictor
from utility import GeographicData
from datetime import datetime
import pandas as pd
import numpy as np

# Interactive CLI for route optimization
class InteractiveRouteOptimizer:


    def __init__(self):
        self.predictor = RoutePredictor()
        self.geo_data = GeographicData()

    def get_user_input(self):
        print("\n" + "=" * 70)
        print(" INTELLIGENT ROUTE OPTIMIZATION SYSTEM - USER INPUT")


        # Get transport mode
        print("\n TRANSPORT MODE SELECTION")
        print("1. SHIP (Maritime Freight)")
        print("2. AIR (Air Freight)")

        while True:
            try:
                mode_choice = int(input("\nSelect transport mode (1 or 2): "))
                if mode_choice == 1:
                    transport_mode = "SHIP"
                    break
                elif mode_choice == 2:
                    transport_mode = "AIR"
                    break
                else:
                    print(" Invalid choice. Please enter 1 or 2.")
            except ValueError:
                print(" Please enter a valid number.")

        # Get origin country
        print(f"\n ORIGIN COUNTRY SELECTION - {transport_mode} MODE")
        if transport_mode == "SHIP":
            countries = list(self.geo_data.country_ports.keys())
        else:
            countries = list(self.geo_data.country_airports.keys())

        print("\nAvailable countries:")
        for i, country in enumerate(countries, 1):
            print(f"  {i}. {country}")

        while True:
            try:
                origin_choice = int(input(f"\nSelect origin country (1-{len(countries)}): "))
                if 1 <= origin_choice <= len(countries):
                    origin_country = countries[origin_choice - 1]
                    break
                else:
                    print(f" Please enter a number between 1 and {len(countries)}.")
            except ValueError:
                print(" Please enter a valid number.")

        # Get destination country
        print(f"\n DESTINATION COUNTRY SELECTION - {transport_mode} MODE")
        print("\nAvailable countries:")
        for i, country in enumerate(countries, 1):
            print(f"  {i}. {country}")

        while True:
            try:
                dest_choice = int(input(f"\nSelect destination country (1-{len(countries)}): "))
                if 1 <= dest_choice <= len(countries):
                    destination_country = countries[dest_choice - 1]
                    if destination_country == origin_country:
                        print(" Warning: Origin and destination are the same country.")
                    break
                else:
                    print(f" Please enter a number between 1 and {len(countries)}.")
            except ValueError:
                print(" Please enter a valid number.")

        # Get optimization priority
        print("\n OPTIMIZATION PRIORITY")
        print("1. Balanced (Cost + Time + Environment)")
        print("2. Cost Minimization")
        print("3. Time Minimization")
        print("4. Eco-Friendly (Minimize Carbon)")
        print("5. Maximum Reliability")

        while True:
            try:
                priority_choice = int(input("\nSelect optimization priority (1-5): "))
                if 1 <= priority_choice <= 5:
                    priorities = {
                        1: "balanced",
                        2: "cost",
                        3: "time",
                        4: "eco",
                        5: "reliability"
                    }
                    optimization_priority = priorities[priority_choice]
                    break
                else:
                    print(" Please enter a number between 1 and 5.")
            except ValueError:
                print(" Please enter a valid number.")

        return {
            'transport_mode': transport_mode,
            'origin_country': origin_country,
            'destination_country': destination_country,
            'optimization_priority': optimization_priority
        }

    def display_route_results(self, routes: list, user_input: dict):
        """Display optimized route results to user"""
        print("\n" + "=" * 70)
        print(" OPTIMIZED ROUTE RECOMMENDATIONS")
        print("=" * 70)

        print(f"\n Search Criteria:")
        print(f"   Transport Mode: {user_input['transport_mode']}")
        print(f"   Origin: {user_input['origin_country']}")
        print(f"   Destination: {user_input['destination_country']}")
        print(f"   Optimization Priority: {user_input['optimization_priority'].upper()}")

        print(f"\n Top {min(5, len(routes))} Recommended Routes:")
        print("-" * 70)

        for i, route in enumerate(routes[:5], 1):
            print(f"\n ROUTE {i}: {route.get('route_id', 'N/A')}")
            print(f"   {'─' * 60}")

            if user_input['transport_mode'] == "SHIP":
                print(f"    Vessel: {route.get('vessel_type', 'N/A')}")
                print(f"    From: {route.get('origin', 'N/A')} ({route.get('origin_country', 'N/A')})")
                print(f"    To: {route.get('destination', 'N/A')} ({route.get('destination_country', 'N/A')})")
            else:
                print(f"    Aircraft: {route.get('aircraft_type', 'N/A')}")
                print(f"    From: {route.get('origin', 'N/A')} ({route.get('origin_country', 'N/A')})")
                print(f"    To: {route.get('destination', 'N/A')} ({route.get('destination_country', 'N/A')})")

            print(f"\n    METRICS:")
            print(f"    Distance: {route.get('distance_km', 0):.0f} km")
            print(
                f"   ⏱ Duration: {route.get('duration_hours', 0):.1f} hours ({route.get('duration_days', 0):.1f} days)")
            print(f"    Cost: ${route.get('total_cost_usd', 0):,.2f} (${route.get('cost_per_km_usd', 0):.2f}/km)")
            print(
                f"    Carbon: {route.get('carbon_emissions_tons', 0):.1f} tons CO₂ ({route.get('carbon_per_km_kg', 0):.1f} kg/km)")

            # Visual indicators
            print(f"\n    PERFORMANCE INDICATORS:")
            reliability = route.get('reliability_score', 0)
            if reliability >= 0.9:
                print(f"    Reliability: {reliability:.1%} - EXCELLENT")
            elif reliability >= 0.7:
                print(f"    Reliability: {reliability:.1%} - GOOD")
            else:
                print(f"    Reliability: {reliability:.1%} - NEEDS IMPROVEMENT")

            eco_score = route.get('eco_friendly_score', 0)
            if eco_score >= 0.7:
                print(f"   Eco Score: {eco_score:.1%} - ECO-FRIENDLY")
            elif eco_score >= 0.4:
                print(f"    Eco Score: {eco_score:.1%} - MODERATE")
            else:
                print(f"   ⚠ Eco Score: {eco_score:.1%} - HIGH EMISSIONS")

        self._show_recommendations(routes, user_input)

    def _show_recommendations(self, routes: list, user_input: dict):
        """Show recommendations and insights"""
        print("\n" + "=" * 70)
        print(" RECOMMENDATIONS & INSIGHTS")
        print("=" * 70)

        best_route = routes[0] if routes else None
        if best_route:
            print(f"\nRecommended Route: {best_route.get('route_id', 'N/A')}")

            if user_input['optimization_priority'] == "balanced":
                print("  This route offers the best balance of cost, time, and environmental impact.")
            elif user_input['optimization_priority'] == "cost":
                print(
                    f"  This route saves approximately ${best_route.get('total_cost_usd', 0):,.0f} compared to average.")
            elif user_input['optimization_priority'] == "time":
                print(
                    f"  This route saves approximately {best_route.get('duration_hours', 0):.0f} hours compared to average.")
            elif user_input['optimization_priority'] == "eco":
                print(
                    f"  This route reduces carbon emissions by approximately {best_route.get('carbon_emissions_tons', 0):.0f} tons.")
            elif user_input['optimization_priority'] == "reliability":
                print(
                    f"  This route has {best_route.get('reliability_score', 0):.1%} reliability for on-time delivery.")

            # Alternative options
            if len(routes) > 1:
                print("\n Alternative Options:")
                print(f"  • For better cost: Consider route {routes[min(1, len(routes) - 1)].get('route_id', 'N/A')}")
                if len(routes) > 2:
                    print(
                        f"  • For faster delivery: Consider route {routes[min(2, len(routes) - 1)].get('route_id', 'N/A')}")

    def run(self):
        """Main interactive loop"""
        print("\n" + "=" * 70)
        print(" WELCOME TO INTELLIGENT ROUTE OPTIMIZATION SYSTEM")
        print("=" * 70)
        print("\nThis system provides optimized shipping and air freight routes")
        print("based on real-time data analysis and machine learning models.\n")

        while True:
            # Get user input
            user_input = self.get_user_input()

            # Generate route options
            print(f"\n Analyzing routes from {user_input['origin_country']} to {user_input['destination_country']}...")
            route_options = self.predictor.get_route_options(
                user_input['transport_mode'],
                user_input['origin_country'],
                user_input['destination_country']
            )

            if not route_options:
                print("\n No routes found for the selected criteria.")
                print("Please try different countries or transport mode.")
            else:
                print(f"✓ Found {len(route_options)} possible route options")

                # Rank routes based on priority
                print(f" Optimizing for {user_input['optimization_priority']}...")
                ranked_routes = self.predictor.rank_routes(route_options, user_input['optimization_priority'])

                # Display results
                self.display_route_results(ranked_routes, user_input)

                # Save results
                save_choice = input("\n Save these results to file? (y/n): ").lower()
                if save_choice == 'y':
                    self.predictor.save_results(ranked_routes, user_input)

            # Ask for another search
            another = input("\n Would you like to search for another route? (y/n): ").lower()
            if another != 'y':

                print(" Thank you for using Intelligent Route Optimization System!")

                break


if __name__ == "__main__":
    optimizer = InteractiveRouteOptimizer()
    optimizer.run()