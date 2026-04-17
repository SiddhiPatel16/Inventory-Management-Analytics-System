import csv
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter



class Order:
    def __init__(self, row):
        self.index = row.get("index", "")
        self.order_id = row.get("Order ID", "")
        self.date = row.get("Date", "")
        self.status = row.get("Status", "")
        self.fulfilment = row.get("Fulfilment", "")
        self.sales_channel = row.get("Sales Channel", "")
        self.ship_service_level = row.get("ship-service-level", "")
        self.style = row.get("Style", "")
        self.sku = row.get("SKU", "")
        self.category = row.get("Category", "")
        self.size = row.get("Size", "")
        self.asin = row.get("ASIN", "")
        self.courier_status = row.get("Courier Status", "")
        self.qty = int(row.get("Qty", 0) or 0)

        amt = row.get("Amount", "").strip()
        self.amount = float(amt) if amt else 0.0

        self.ship_city = row.get("ship-city", "")
        self.ship_state = row.get("ship-state", "")
        self.ship_country = row.get("ship-country", "")
        self.promotion_ids = row.get("promotion-ids", "")

    def __str__(self):
        return f"Order({self.order_id}, {self.date}, {self.status}, Qty={self.qty}, Amount={self.amount})"




class OrderManager:
    def __init__(self):
        self.orders = []

    def load_csv(self, filename):
        with open(filename, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.orders.append(Order(row))
        print(f"[OK] Loaded {len(self.orders)} orders")

   

    # 1. Top Sales Analysis


    def top_products_by_amount(self, n):
        data = {}
        for o in self.orders:
            if o.sku:
                data[o.sku] = data.get(o.sku, 0) + o.amount
        return sorted(data.items(), key=lambda x: x[1], reverse=True)[:n]

    def top_products_by_qty(self, n):
        data = {}
        for o in self.orders:
            if o.sku:
                data[o.sku] = data.get(o.sku, 0) + o.qty
        return sorted(data.items(), key=lambda x: x[1], reverse=True)[:n]

    # 2. Sales by Location
    def total_sales_by_city(self, city):
        return round(sum(o.amount for o in self.orders if o.ship_city.lower() == city.lower()), 2)

    def total_sales_by_state(self, state):
        return round(sum(o.amount for o in self.orders if o.ship_state.lower() == state.lower()), 2)

    # 3. Order Status Count
    def order_status_count(self):
        count = {}
        for o in self.orders:
            count[o.status] = count.get(o.status, 0) + 1
        return count

    # 4. Category Performance
    def category_performance(self):
        data = {}
        for o in self.orders:
            if o.category:
                if o.category not in data:
                    data[o.category] = {"amount": 0, "qty": 0}
                data[o.category]["amount"] += o.amount
                data[o.category]["qty"] += o.qty
        return data

    # 5. CLV
    def calculate_clv(self):
        clv = {}
        for o in self.orders:
            clv[o.order_id] = clv.get(o.order_id, 0) + o.amount
        return clv

    def top_customers_by_clv(self, n):
        clv = self.calculate_clv()
        return sorted(clv.items(), key=lambda x: x[1], reverse=True)[:n]

    # 6. Stockout Frequency
    def stockout_frequency_by_sku(self, top_n=10):
    
        freq = {}

        for o in self.orders:
            if o.status and "cancel" in o.status.lower():
                if o.sku:
                    freq[o.sku] = freq.get(o.sku, 0) + 1

    # Sort by frequency (descending)
        sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)

        return sorted_freq[:top_n]


    # 7. Seasonal Patterns
    def orders_by_month(self):
        data = {}
        for o in self.orders:
            try:
                m = datetime.strptime(o.date, "%m-%d-%y").strftime("%Y-%m")
                data[m] = data.get(m, 0) + 1
            except:
                pass
        return dict(sorted(data.items()))

    # 8. Inventory Turnover
    def inventory_turnover_ratio(self, assumed_stock=100):
        total_qty = sum(o.qty for o in self.orders)
        unique_skus = len(set(o.sku for o in self.orders if o.sku))
        return round(total_qty / (unique_skus * assumed_stock), 2) if unique_skus else 0

    # 9. Promotion Analysis
    def promotion_analysis(self, top_n=5):
        promo = {}

        for o in self.orders:
            if o.promotion_ids:
                promos = o.promotion_ids.split(",")  # split multiple promotions
                for p in promos:
                    p = p.strip()
                    if not p:
                        continue

                    if p not in promo:
                        promo[p] = {"orders": 0, "sales": 0.0}

                    promo[p]["orders"] += 1
                    promo[p]["sales"] += o.amount

    #10 sort by number of orders (descending)
        sorted_promos = sorted(
            promo.items(),
            key=lambda x: x[1]["orders"],
            reverse=True
        )

        return sorted_promos[:top_n]


    
    # PART 4: VISUALIZATION
    

 

    def plot_top_states_by_sales(self, top_n=10):
        import matplotlib.pyplot as plt
        from matplotlib.ticker import StrMethodFormatter

        state_sales = {}

   
        for o in self.orders:
            if o.ship_state and o.amount:
                state = o.ship_state.strip().upper()
                state_sales[state] = state_sales.get(state, 0) + o.amount

    
        sorted_states = sorted(
            state_sales.items(),  
            key=lambda x: x[1],
            reverse=True
        )[:top_n]

        states = [s[0] for s in sorted_states]
        sales = [s[1] for s in sorted_states]

        plt.figure(figsize=(12, 6))
        plt.bar(states, sales)
        plt.xlabel("State")
        plt.ylabel("Total Sales (INR)")
        plt.title(f"Top {top_n} States by Sales")

    
        plt.gca().yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))

        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()



    def plot_order_status_distribution(self):
    
        status_count = {}
        for o in self.orders:
            if o.status:
                status = o.status.strip()
                status_count[status] = status_count.get(status, 0) + 1

    
        sorted_status = sorted(status_count.items(), key=lambda x: x[1], reverse=True)

    
        labels = []
        sizes = []
        others_count = 0

        for status, count in sorted_status:
            if count / len(self.orders) < 0.02:   # <2% goes to Others
                others_count += count
            else:
                labels.append(status)
                sizes.append(count)

        if others_count > 0:
            labels.append("Others")
            sizes.append(others_count)

   
        plt.figure(figsize=(10, 7))
        wedges, texts, autotexts = plt.pie(
            sizes,
            autopct='%1.1f%%',
            startangle=140,
            textprops={'fontsize': 10}
        )

        plt.title("Order Status Distribution", fontsize=14)

    
        plt.legend(
            wedges,
            labels,
            title="Order Status",
            loc="center left",
            bbox_to_anchor=(1, 0.5)
        )

        plt.tight_layout()
        plt.show()


    def plot_sales_by_category(self):
        category_sales = {}

        for o in self.orders:
            if o.category:
                category_sales[o.category] = category_sales.get(o.category, 0) + o.amount

        categories = list(category_sales.keys())
        sales = list(category_sales.values())

        plt.figure(figsize=(10, 5))
        plt.bar(categories, sales)
        plt.xticks(rotation=45, ha="right")
        plt.xlabel("Category")
        plt.ylabel("Total Sales")
        plt.title("Total Sales by Category")
        plt.ticklabel_format(style='plain', axis='y')

        plt.tight_layout()
        plt.show()

    def plot_sales_trend(self):
        monthly_sales = {}

        for o in self.orders:
            try:
                month = datetime.strptime(o.date, "%m-%d-%y").strftime("%Y-%m")
                monthly_sales[month] = monthly_sales.get(month, 0) + o.amount
            except:
                continue

        months = sorted(monthly_sales.keys())
        sales = [monthly_sales[m] for m in months]

        plt.figure(figsize=(10, 5))
        plt.plot(months, sales, marker="o")
        plt.xticks(rotation=45)
        plt.xlabel("Month")
        plt.ylabel("Total Sales")
        plt.title("Monthly Sales Trend")
        plt.ticklabel_format(style='plain', axis='y')
        for x, y in zip(months, sales):
            plt.text(x, y, f"{int(y)}", ha="center", va="bottom", fontsize=9)
        plt.tight_layout()
        plt.show()





class UserManager:
    def __init__(self):
        self.users = {}

    def create_user(self, username, password, role):
        self.users[username] = {"password": password, "role": role}

    def authenticate(self, username, password):
        user = self.users.get(username)
        if user and user["password"] == password:
            return user["role"]
        return None




def run_cli(order_manager, role):
    while True:
        print("\n========= MENU =========")
        print("1. Top Products by Amount")
        print("2. Top Products by Quantity")
        print("3. Sales by City")
        print("4. Sales by State")
        print("5. Order Status Count")
        print("6. Category Performance")
        print("7. Top N Customers by CLV")
        print("8. Stockout Frequency")
        print("9. Seasonal Purchasing Patterns")
        print("10. Inventory Turnover Ratio")
        print("11. Promotion Analysis")
        print("\n--- VISUALIZATIONS ---")
        print("12. Sales by State (Bar Chart)")
        print("13. Order Status Distribution (Pie Chart)")
        print("14. Sales by Category (Bar Chart)")
        print("15. Monthly Sales Trend (Line Chart)")
        print("16. Exit")

        choice = input("Enter your choice: ").strip()

        # 1. Top products by amount
        if choice == "1":
            n = int(input("Enter N: "))
            result = order_manager.top_products_by_amount(n)
            print("\n--- TOP PRODUCTS BY AMOUNT ---")
            for sku, amt in result:
                print(sku, ":", round(amt, 2))

        # 2. Top products by quantity
        elif choice == "2":
            n = int(input("Enter N: "))
            result = order_manager.top_products_by_qty(n)
            print("\n--- TOP PRODUCTS BY QUANTITY ---")
            for sku, qty in result:
                print(sku, ":", qty)

        # 3. Sales by city
        elif choice == "3":
            city = input("Enter City: ").strip().upper()
            total = order_manager.total_sales_by_city(city)
            print("\nTotal Sales in", city, ":", round(total, 2))

        # 4. Sales by state
        elif choice == "4":
            state = input("Enter State: ").strip().upper()
            total = order_manager.total_sales_by_state(state)
            print("\nTotal Sales in", state, ":", round(total, 2))

        # 5. Order status count
        elif choice == "5":
            print("\n--- ORDER STATUS COUNT ---")
            data = order_manager.order_status_count()
            for status, count in data.items():
                print(status, ":", count)

        # 6. Category performance
        elif choice == "6":
            print("\n--- CATEGORY PERFORMANCE ---")
            data = order_manager.category_performance()
            for cat, val in data.items():
                print(cat, "=> Amount:", round(val["amount"], 2), "| Qty:", val["qty"])

        # 7. CLV
        elif choice == "7":
            n = int(input("Enter N: "))
            print("\n--- TOP CUSTOMERS BY CLV ---")
            data = order_manager.top_customers_by_clv(n)
            for oid, amt in data:
                print(oid, ":", round(amt, 2))

        # 8. Stockout frequency
        elif choice == "8":
            print("\n--- STOCKOUT FREQUENCY (Top 10 SKUs) ---")
            data = order_manager.stockout_frequency_by_sku(10)
            for sku, count in data:
                print(f"{sku} : {count}")


        # 9. Seasonal purchasing patterns
        elif choice == "9":
            print("\n--- ORDERS BY MONTH ---")
            data = order_manager.orders_by_month()
            for month, count in data.items():
                print(month, ":", count)

        # 10. Inventory turnover ratio
        elif choice == "10":
            ratio = order_manager.inventory_turnover_ratio()
            print("\n--- INVENTORY TURNOVER RATIO ---")
            print("Turnover Ratio:", ratio)

        # 11. Promotion analysis
        elif choice == "11":
            print("\n--- PROMOTION ANALYSIS (Top 5) ---")
            result = order_manager.promotion_analysis(5)

            for promo_id, data in result:
                print(f"{promo_id} -> Orders: {data['orders']} | Sales: {round(data['sales'], 2)}")


        elif choice == "12":
            n = int(input("Enter Top N states: "))
            order_manager.plot_top_states_by_sales(n)
           

        elif choice == "13":
            order_manager.plot_order_status_distribution()


        elif choice == "14":
            order_manager.plot_sales_by_category()

        elif choice == "15":
            order_manager.plot_sales_trend()

        # 12. Exit
        elif choice == "16":
            print("Exiting system...")
            break

        else:
            print("Invalid choice. Try again.")


# MAIN


if __name__ == "__main__":
    manager = OrderManager()
    manager.load_csv("Amazon Sale Report.csv")

    users = UserManager()
    users.create_user("admin", "admin123", "Manager")
    users.create_user("junior", "junior123", "Junior Manager")

    print("\n--- LOGIN ---")
    u = input("Username: ")
    p = input("Password: ")

    role = users.authenticate(u, p)
    if role:
        print("Welcome", role)
        run_cli(manager, role)
    else:
        print("Invalid login")
