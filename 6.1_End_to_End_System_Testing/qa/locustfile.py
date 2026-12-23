from locust import HttpUser, between, task


class FoodDeliveryUser(HttpUser):
    wait_time = between(1, 3)

    @task(2)
    def check_health(self):
        self.client.get("/api/health")

    @task(3)
    def browse_restaurants(self):
        res = self.client.get("/api/restaurants")
        if res.status_code == 200:
            restaurants = res.json().get("restaurants", [])
            if restaurants:
                rid = restaurants[0]["restaurant_id"]
                self.client.get(f"/api/restaurants/{rid}/menu")
