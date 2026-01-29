import os
import time
import requests
import json

class PoscakeClient:
    def __init__(self):
        self.shop_id = os.getenv("shop_id")
        self.api_key = os.getenv("api_key")


    def scan_order(self, order_id):
        """
        Quét thông tin đơn hàng từ API Poscake.
        """
        if not self.shop_id or not self.api_key:
            return {"success": False, "message": "Missing shop_id or api_key in .env"}

        url = f"https://pos.pages.fm/api/v1/shops/{self.shop_id}/orders/{order_id}?api_key={self.api_key}"
        
        try:
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse items info
                items_info = []
                if "data" in data and "items" in data["data"]:
                    for item in data["data"]["items"]:
                        var_info = item.get("variation_info", {})
                        if not var_info:
                            continue
                            
                        name = var_info.get("name", "")
                        detail = var_info.get("detail", "")
                        full_name = f"{name} {detail}".strip()
                        weight = var_info.get("weight", 0)
                        
                        items_info.append({
                            "name": full_name,
                            "weight": weight
                        })

                return {"success": True, "message": "Scan OK", "data": data, "items": items_info}
            else:
                return {
                    "success": False, 
                    "message": f"API Error {response.status_code}: {response.text[:100]}"
                }
        except Exception as e:
            return {"success": False, "message": f"Exception: {str(e)}"}

    def update_order(self, order_id, items):
        """
        Cập nhật thông tin đơn hàng (khối lượng).
        """
        if not self.shop_id or not self.api_key:
            return {"success": False, "message": "Missing shop_id or api_key in .env"}

        url = f"https://pos.pages.fm/api/v1/shops/{self.shop_id}/orders/{order_id}?api_key={self.api_key}"
        
        payload = json.dumps({
            "items": items
        })
        headers = {
            'Content-Type': 'application/json'
        }

        try:
            response = requests.request("PUT", url, headers=headers, data=payload, timeout=10)
            
            if response.status_code == 200:
                # Assuming 200 is success, map response if needed
                return {"success": True, "message": "Update OK"}
            else:
                return {
                    "success": False, 
                    "message": f"API Error {response.status_code}: {response.text[:100]}"
                }
        except Exception as e:
            return {"success": False, "message": f"Exception: {str(e)}"}
