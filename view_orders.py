"""
Script to view all orders from the database
"""
import sys
from backend import create_app, db
from backend.models import Order, OrderItem, User, Product
from datetime import datetime

def view_orders():
    """Display all orders with details"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*80)
        print("VIORA - عرض جميع الطلبات")
        print("="*80 + "\n")
        
        # Get all orders
        orders = Order.query.order_by(Order.created_at.desc()).all()
        
        if not orders:
            print("❌ لا توجد طلبات في قاعدة البيانات")
            return
        
        print(f"📦 إجمالي الطلبات: {len(orders)}\n")
        
        for order in orders:
            # Get user info
            user = User.query.get(order.user_id)
            username = user.username if user else "غير معروف"
            email = user.email if user else "غير معروف"
            
            print("-" * 80)
            print(f"🆔 رقم الطلب: {order.id}")
            print(f"👤 العميل: {username} ({email})")
            print(f"💰 المبلغ الإجمالي: {order.total_amount:.2f} جنيه")
            print(f"📊 الحالة: {order.status}")
            print(f"💳 طريقة الدفع: {order.payment_method or 'غير محدد'}")
            print(f"📅 تاريخ الطلب: {order.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            if order.shipping_address:
                print(f"📍 عنوان الشحن: {order.shipping_address}")
            
            # Get order items
            print(f"\n   📋 المنتجات ({len(order.items)}):")
            
            if order.items:
                for item in order.items:
                    product = Product.query.get(item.product_id)
                    product_name = product.name if product else f"منتج #{item.product_id}"
                    print(f"      • {product_name}")
                    print(f"        الكمية: {item.quantity} | السعر: {item.price:.2f} جنيه | الإجمالي: {item.quantity * item.price:.2f} جنيه")
            else:
                print("      لا توجد منتجات في هذا الطلب")
            
            print()
        
        print("=" * 80)
        print(f"\n✅ تم عرض {len(orders)} طلب بنجاح\n")

def view_orders_summary():
    """Display orders summary statistics"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*80)
        print("VIORA - ملخص الطلبات")
        print("="*80 + "\n")
        
        # Total orders
        total_orders = Order.query.count()
        print(f"📦 إجمالي الطلبات: {total_orders}")
        
        # Orders by status
        pending = Order.query.filter_by(status='pending').count()
        processing = Order.query.filter_by(status='processing').count()
        shipped = Order.query.filter_by(status='shipped').count()
        delivered = Order.query.filter_by(status='delivered').count()
        cancelled = Order.query.filter_by(status='cancelled').count()
        
        print(f"\n📊 الطلبات حسب الحالة:")
        print(f"   ⏳ قيد الانتظار: {pending}")
        print(f"   🔄 قيد المعالجة: {processing}")
        print(f"   🚚 تم الشحن: {shipped}")
        print(f"   ✅ تم التسليم: {delivered}")
        print(f"   ❌ ملغي: {cancelled}")
        
        # Total revenue
        total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
        print(f"\n💰 إجمالي الإيرادات: {total_revenue:.2f} جنيه")
        
        # Average order value
        avg_order = total_revenue / total_orders if total_orders > 0 else 0
        print(f"📈 متوسط قيمة الطلب: {avg_order:.2f} جنيه")
        
        print("\n" + "="*80 + "\n")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'summary':
        view_orders_summary()
    else:
        view_orders()
