"""
Database Manager - إدارة قاعدة البيانات
"""
import sys
from backend import create_app, db
from backend.models import Order, OrderItem, User, Product, Category, CartItem

def view_all_data():
    """عرض جميع البيانات في قاعدة البيانات"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*80)
        print("VIORA - عرض جميع البيانات")
        print("="*80 + "\n")
        
        # Users
        users = User.query.all()
        print(f"👥 المستخدمين ({len(users)}):")
        for user in users:
            print(f"   • {user.username} ({user.email}) - Admin: {user.is_admin}")
        
        # Categories
        categories = Category.query.all()
        print(f"\n📂 الفئات ({len(categories)}):")
        for cat in categories:
            print(f"   • {cat.name}")
        
        # Products
        products = Product.query.all()
        print(f"\n🛍️ المنتجات ({len(products)}):")
        for prod in products:
            print(f"   • {prod.name} - {prod.price} جنيه (المخزون: {prod.stock})")
        
        # Orders
        orders = Order.query.all()
        print(f"\n📦 الطلبات ({len(orders)}):")
        for order in orders:
            user = User.query.get(order.user_id)
            username = user.username if user else "غير معروف"
            print(f"   • طلب #{order.id} - {username} - {order.total_amount} جنيه - {order.status}")
        
        # Cart Items
        cart_items = CartItem.query.all()
        print(f"\n🛒 عناصر السلة ({len(cart_items)}):")
        for item in cart_items:
            user = User.query.get(item.user_id)
            product = Product.query.get(item.product_id)
            username = user.username if user else "غير معروف"
            product_name = product.name if product else "غير معروف"
            print(f"   • {username} - {product_name} x{item.quantity}")
        
        print("\n" + "="*80 + "\n")

def search_order(order_id):
    """البحث عن طلب معين"""
    app = create_app()
    
    with app.app_context():
        order = Order.query.get(order_id)
        
        if not order:
            print(f"\n❌ لم يتم العثور على طلب برقم {order_id}\n")
            return
        
        user = User.query.get(order.user_id)
        
        print("\n" + "="*80)
        print(f"تفاصيل الطلب #{order_id}")
        print("="*80 + "\n")
        
        print(f"👤 العميل: {user.username if user else 'غير معروف'}")
        print(f"📧 البريد: {user.email if user else 'غير معروف'}")
        print(f"💰 المبلغ: {order.total_amount:.2f} جنيه")
        print(f"📊 الحالة: {order.status}")
        print(f"💳 طريقة الدفع: {order.payment_method or 'غير محدد'}")
        print(f"📅 التاريخ: {order.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if order.shipping_address:
            print(f"📍 العنوان: {order.shipping_address}")
        
        print(f"\n📋 المنتجات:")
        for item in order.items:
            product = Product.query.get(item.product_id)
            product_name = product.name if product else f"منتج #{item.product_id}"
            print(f"   • {product_name}")
            print(f"     الكمية: {item.quantity} | السعر: {item.price:.2f} | الإجمالي: {item.quantity * item.price:.2f} جنيه")
        
        print("\n" + "="*80 + "\n")

def update_order_status(order_id, new_status):
    """تحديث حالة الطلب"""
    app = create_app()
    
    valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
    
    if new_status not in valid_statuses:
        print(f"\n❌ حالة غير صحيحة. الحالات المتاحة: {', '.join(valid_statuses)}\n")
        return
    
    with app.app_context():
        order = Order.query.get(order_id)
        
        if not order:
            print(f"\n❌ لم يتم العثور على طلب برقم {order_id}\n")
            return
        
        old_status = order.status
        order.status = new_status
        db.session.commit()
        
        print(f"\n✅ تم تحديث حالة الطلب #{order_id} من '{old_status}' إلى '{new_status}'\n")

def delete_order(order_id):
    """حذف طلب"""
    app = create_app()
    
    with app.app_context():
        order = Order.query.get(order_id)
        
        if not order:
            print(f"\n❌ لم يتم العثور على طلب برقم {order_id}\n")
            return
        
        db.session.delete(order)
        db.session.commit()
        
        print(f"\n✅ تم حذف الطلب #{order_id} بنجاح\n")

def show_help():
    """عرض المساعدة"""
    print("\n" + "="*80)
    print("VIORA Database Manager - مدير قاعدة البيانات")
    print("="*80 + "\n")
    print("الاستخدام:")
    print("  python db_manager.py [command] [arguments]")
    print("\nالأوامر المتاحة:")
    print("  view              - عرض جميع البيانات")
    print("  search <id>       - البحث عن طلب معين")
    print("  update <id> <status> - تحديث حالة طلب")
    print("  delete <id>       - حذف طلب")
    print("  help              - عرض هذه المساعدة")
    print("\nأمثلة:")
    print("  python db_manager.py view")
    print("  python db_manager.py search 1")
    print("  python db_manager.py update 1 shipped")
    print("  python db_manager.py delete 1")
    print("\n" + "="*80 + "\n")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        show_help()
    elif sys.argv[1] == 'view':
        view_all_data()
    elif sys.argv[1] == 'search' and len(sys.argv) > 2:
        search_order(int(sys.argv[2]))
    elif sys.argv[1] == 'update' and len(sys.argv) > 3:
        update_order_status(int(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == 'delete' and len(sys.argv) > 2:
        delete_order(int(sys.argv[2]))
    elif sys.argv[1] == 'help':
        show_help()
    else:
        print("\n❌ أمر غير صحيح. استخدم 'python db_manager.py help' للمساعدة\n")
