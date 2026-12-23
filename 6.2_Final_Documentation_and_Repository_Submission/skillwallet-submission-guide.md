# SkillWallet Submission Checklist

1. **GitHub Sync (Deliverables tab)**
   - Click **Sync Now** next to `VIshwas8977/next-gen-online-food_6b10fe53194a36d031e436d0_1796879979` (all 6 deliverable folders are pushed up to commit `4a4cf1d`).

2. **Deliverables Tab (6 Items)**
   - **#1 Flask Backend & React UI Source Code**: Link `https://github.com/VIshwas8977/next-gen-online-food_6b10fe53194a36d031e436d0_1796879979/tree/main/Flask%20Backend%20%26%20React%20UI%20Source%20Code`
   - **#2 DynamoDB Database Schema Scripts**: Link `https://github.com/VIshwas8977/next-gen-online-food_6b10fe53194a36d031e436d0_1796879979/tree/main/DynamoDB%20Database%20Schema%20Scripts`
   - **#3 SNS Notification Integration Module**: Link `https://github.com/VIshwas8977/next-gen-online-food_6b10fe53194a36d031e436d0_1796879979/tree/main/SNS%20Notification%20Integration%20Module`
   - **#4 IAM Policies & EC2 Provisioning Guide**: Link `https://github.com/VIshwas8977/next-gen-online-food_6b10fe53194a36d031e436d0_1796879979/tree/main/IAM%20Policies%20%26%20EC2%20Provisioning%20Guide`
   - **#5 Deployed Production App on AWS EC2**: Link `http://18.61.33.185/`
   - **#6 Project Report, Demo Video & GitHub Repository**: Upload `c:\Games\AWS CERT\Instructions\Project_Report.pdf` + your recorded screen demo video + link `https://github.com/VIshwas8977/next-gen-online-food_6b10fe53194a36d031e436d0_1796879979`

3. **Quick 2-Minute Demo Video Shot List**
   - Open `http://18.61.33.185/` in Edge -> show Restaurants list (`Spice Hub Kitchen`, `Deccan Biryani House`, `Tiffin & Dosa Corner`).
   - Log in as **Customer** (`customer@fooddelivery.local` / `password123`), open a menu, add a dish, go to Cart, and click **Place Order** -> show **Order Tracking** (`PLACED`).
   - Log in as **Restaurant** (`restaurant@fooddelivery.local` / `password123`), open Dashboard -> click **Mark Preparing** (`PREPARING`).
   - Log in as **Delivery** (`rider@fooddelivery.local` / `password123`), click **Pick Up Order** (`PICKED_UP`), then **Mark Delivered** (`DELIVERED`).
   - Briefly show AWS Console (EC2 `i-0120060449016ef31`, 5 DynamoDB tables, SNS `FoodDeliveryOrderUpdates`, IAM `FoodDeliveryEC2Role`).

4. **About `info.txt` in SkillWallet Repo**
   - Each folder had `info.txt` (`Documentation folder created using API`) placed by SkillWallet itself when it auto-created the repo during setup — leave it as-is.
