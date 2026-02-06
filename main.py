import sys
import os
import time
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich import print as rprint
from dotenv import load_dotenv

# Import API client
from poscake_api import PoscakeClient

# Load environment variables - SECURITY: Only load from external .env file
if getattr(sys, 'frozen', False):
    # Running as compiled executable - ONLY look for .env next to .exe
    application_path = os.path.dirname(sys.executable)
else:
    # Running as script
    application_path = os.path.dirname(os.path.abspath(__file__))

# Support both .env and .env.txt for user convenience
env_path = os.path.join(application_path, '.env')
env_txt_path = os.path.join(application_path, '.env.txt')
config_path = os.path.join(application_path, 'config.txt')

# Check for config files in order of priority
loaded_config = None
for config_file in [env_path, env_txt_path, config_path]:
    if os.path.exists(config_file):
        load_dotenv(dotenv_path=config_file)
        print(f"Loaded config from: {config_file}")
        loaded_config = config_file
        break

if not loaded_config:
    # SECURITY: Do NOT fallback to bundled .env or default behavior
    print("=" * 60)
    print("LỖI: Không tìm thấy file cấu hình!")
    print(f"Vui lòng tạo 1 trong các file sau tại thư mục chứa tool:")
    print(f"  - .env")
    print(f"  - .env.txt")
    print(f"  - config.txt")
    print("")
    print("Nội dung file cần có:")
    print("  shop_id=YOUR_SHOP_ID")
    print("  api_key=YOUR_API_KEY")
    print("=" * 60)
    input("\nNhấn Enter để thoát...")
    sys.exit(1)

console = Console()

def get_user_input():
    """
    Get multi-line input from user for order IDs.
    """
    print("DEBUG: Entering get_user_input()")  # Debug
    sys.stdout.flush()
    
    # console.clear() # Removed to prevent hiding errors/instructions
    console.rule("[bold blue]Poscake Cập nhật Khối lượng Order[/bold blue]")
    console.print("\n[green]Nhập danh sách mã đơn hàng (mỗi mã 1 dòng hoặc cách nhau bằng dấu cách).[/green]")
    console.print("[dim]Nhập xong nhấn Enter 2 lần (dòng trống) để tiếp tục.[/dim]") # Clearer instruction

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if not line:
            break
        lines.append(line)

    # Process input: Handle both newlines and spaces
    orders = []
    for line in lines:
        parts = line.split()
        for part in parts:
            clean_part = part.strip()
            if clean_part:
                # Handle slash format: 29/01/54/123930 -> 123930
                if "/" in clean_part:
                    clean_part = clean_part.split("/")[-1]
                orders.append(clean_part)
    
    return list(set(orders))  # Remove duplicates

def confirm_orders(orders):
    """
    Show order summary and ask for confirmation.
    """
    count = len(orders)
    if count == 0:
        console.print("\n[bold red]Không tìm thấy đơn hàng nào![/bold red]")
        return False, None

    console.print(f"\n[bold cyan]Có tổng cộng:[/bold cyan] [bold green]{count}[/bold green] đơn hàng.")
    
    # Show first few orders as example
    preview = ", ".join(orders[:5])
    if count > 5:
        preview += ", ..."
    console.print(f"[dim]Mã đơn hàng lần lượt là: {preview}[/dim]")

    # Ask for target weight
    while True:
        target_weight = Prompt.ask("\nBạn muốn thay đổi khối lượng bao nhiêu?")
        if not target_weight.strip():
            console.print("[red]Vui lòng nhập khối lượng (không được để trống)![/red]")
            continue
        
        try:
            # Validate number
            val = int(target_weight)
            # Format: 50000 -> 50.000 for display (common in VN)
            formatted_gram = f"{val:,}".replace(",", ".")
            val_kg = val / 1000
            
            console.print(f"[yellow]Khối lượng mục tiêu bạn muốn thay đổi là:[/yellow] [bold cyan]{formatted_gram} gram[/bold cyan] (quy đổi ra [bold cyan]{val_kg} kg[/bold cyan])")
            break
        except ValueError:
             console.print("[red]Vui lòng nhập định dạng số nguyên hợp lệ![/red]")

    if Confirm.ask("\nBạn có chắc chắn muốn xử lý danh sách này không?"):
        return True, target_weight
    return False, None

def main():
    print("Initializing application...")
    sys.stdout.flush()  # Ensure output is displayed
    
    api = PoscakeClient()
    if not api.shop_id or not api.api_key:
         console.print("[bold red]WARNING: shop_id or api_key missing in .env[/bold red]")
    else:
         console.print(f"[dim]Loaded shop_id: {api.shop_id}[/dim]")
    
    print("Starting main loop...")  # Debug
    sys.stdout.flush()
    
    while True:
        orders = get_user_input()
        
        confirmed, target_weight = confirm_orders(orders)
        
        if not confirmed:
            if Confirm.ask("Bạn có muốn nhập lại không?"):
                continue
            else:
                console.print("[bold blue]Đã hủy bỏ.[/bold blue]")
                sys.exit(0)

        # Process Logic
        console.print(f"\n[bold magenta]Bắt đầu xử lý (Mục tiêu: {target_weight})...[/bold magenta]")
        
        results = {"success": [], "failed": []}

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Processing...", total=len(orders))
            
            for order_id in orders:
                progress.update(task, description=f"[cyan]Xử lý: {order_id}")
                
                # Step 1: Scan
                scan_res = api.scan_order(order_id)
                if not scan_res.get("success"):
                    results["failed"].append({"id": order_id, "step": "Scan", "error": scan_res.get("message")})
                    progress.advance(task)
                    continue
                
                # Show scanned info log
                items = scan_res.get("items", [])
                total_weight = sum(i.get('weight', 0) for i in items)
                item_desc = ", ".join([f"{i['name']} ({i['weight']}g)" for i in items])
                progress.console.log(f"[green]{order_id} ({total_weight}g):[/green] {item_desc}")

                # Step 2: Update
                # scan_res['data'] is the full response json.
                # structure: { "data": { "items": [...] }, "success": true }
                resp_json = scan_res.get("data", {})
                
                # Check if items are in resp_json['data']['items']
                raw_items = []
                if "data" in resp_json and "items" in resp_json["data"]:
                    raw_items = resp_json["data"]["items"]
                elif "items" in resp_json:
                    # Fallback if structure is flat
                    raw_items = resp_json["items"]

                if raw_items:
                    # Calculate new items payload with target weight
                    # Goal: Σ(weight × quantity) = target_weight
                    # Strategy: Give base weight to all, then adjust LAST item to match exact total
                    new_items_payload = []
                    try:
                        w_target = int(target_weight)
                    except ValueError:
                        w_target = 0

                    # Calculate total quantity (sum of all item quantities)
                    total_quantity = sum(item.get("quantity", 1) for item in raw_items)

                    if total_quantity > 0:
                        # Base weight per unit (no rounding for accuracy)
                        weight_per_unit = w_target // total_quantity

                        # Calculate how much we're short after base distribution
                        current_total = weight_per_unit * total_quantity
                        deficit = w_target - current_total

                        # Distribute weights
                        for idx, item in enumerate(raw_items):
                            item_qty = item.get("quantity", 1)

                            if idx == len(raw_items) - 1:
                                # LAST item: adjust to make total exactly match target
                                # Add the deficit to this item's weight
                                additional_per_unit = deficit // item_qty
                                item_weight = weight_per_unit + additional_per_unit

                                # Handle remaining grams that don't divide evenly
                                if deficit % item_qty != 0:
                                    item_weight += 1  # Round up to ensure total >= target
                            else:
                                # Other items: use base weight
                                item_weight = weight_per_unit

                            if "variation_info" in item:
                                item["variation_info"]["weight"] = item_weight

                            new_items_payload.append(item)
                    else:
                        # No items - shouldn't happen, but handle gracefully
                        for item in raw_items:
                            new_items_payload.append(item)

                    update_res = api.update_order(order_id, new_items_payload)
                    
                    if not update_res.get("success"):
                        results["failed"].append({"id": order_id, "step": "Update", "error": update_res.get("message")})
                    else:
                        results["success"].append(order_id)
                else:
                    results["failed"].append({"id": order_id, "step": "Update", "error": "No items data to update"})
                
                progress.advance(task)

        # Final Report
        console.rule("[bold blue]Hoàn thành[/bold blue]")
        console.print(f"\n[bold green]Thành công: {len(results['success'])}[/bold green]")
        console.print(f"[bold red]Thất bại: {len(results['failed'])}[/bold red]")

        if results["failed"]:
            console.print("\n[bold red]Danh sách lỗi:[/bold red]")
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Order ID")
            table.add_column("Bước")
            table.add_column("Lỗi")
            
            for item in results["failed"]:
                table.add_row(item["id"], item["step"], str(item["error"]))
            
            console.print(table)
        
        if not Confirm.ask("\nBạn có muốn tiếp tục xử lý danh sách khác không?"):
            console.print("[bold blue]Tạm biệt![/bold blue]")
            break

if __name__ == "__main__":
    try:
        main()
    except BaseException as e:
        if isinstance(e, SystemExit):
             if e.code != 0:
                  print(f"\nTerminated with exit code: {e.code}")
             else:
                  print("\nQuitting...")
        else:
            # Use print() instead of console.print() so errors are always visible
            print(f"\n=== LỖI NGHIÊM TRỌNG ===")
            print(f"Error: {e}")
            print(f"Type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
    finally:
        input("\nNhấn Enter để thoát...")
