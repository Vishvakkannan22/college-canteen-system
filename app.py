from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from werkzeug.utils import secure_filename
from openpyxl.styles import Font, Alignment, PatternFill
import os
import uuid
import openpyxl


app = Flask(__name__)
app.secret_key = 'college-canteen-2024'

# ADD THESE LINES FOR IMAGE UPLOAD
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2MB limit
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Create uploads folder if not exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Create reports folder if not exists
if not os.path.exists('reports'):
    os.makedirs('reports')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# FIXED: Enhanced user database with more fields
users_db = {
    'student@gmail.com': {
        'password': 'student123', 
        'type': 'student', 
        'name': 'Student User',
        'mobile': '9876543210',
        'year': '2nd Year',
        'college_email': 'student@gmail.com'
    },
    'staff@gmail.com': {
        'password': 'staff123', 
        'type': 'staff', 
        'name': 'Staff User',
        'staff_id': 'STAFF001',
        'contact': '9876543211',
        'role': 'Manager'
    }
}

# Menu items
menu_items = {
    '1': {
        'name': 'Masala Dosa', 
        'price': 60, 
        'category': 'breakfast', 
        'description': 'Crispy dosa with potato masala, served with chutney and sambar',
        'image': 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=300&h=200&fit=crop'
    },
    '2': {
        'name': 'Veg Biryani', 
        'price': 120, 
        'category': 'lunch', 
        'description': 'Fragrant basmati rice with mixed vegetables and authentic spices',
        'image': 'https://images.unsplash.com/photo-1563379091339-03246963d96f?w=300&h=200&fit=crop'
    },
    '3': {
        'name': 'Samosa', 
        'price': 25, 
        'category': 'snacks', 
        'description': 'Crispy golden pastry filled with spiced potatoes and peas',
        'image': 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=300&h=200&fit=crop'
    },
    '4': {
        'name': 'Paneer Butter Masala', 
        'price': 150, 
        'category': 'dinner', 
        'description': 'Soft cottage cheese in rich tomato and butter gravy',
        'image': 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=300&h=200&fit=crop'
    },
    '5': {
        'name': 'Idli Sambar', 
        'price': 40, 
        'category': 'breakfast', 
        'description': 'Soft rice cakes served with lentil soup and coconut chutney',
        'image': 'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=300&h=200&fit=crop'
    },
    '6': {
        'name': 'French Fries', 
        'price': 50, 
        'category': 'snacks', 
        'description': 'Crispy golden fries with perfect seasoning',
        'image': 'https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=300&h=200&fit=crop'
    }
}

@app.route('/')
def index():
    return render_template('index.html')

# FIXED: Enhanced login system
@app.route('/login/<user_type>', methods=['GET', 'POST'])
def login(user_type):
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        print(f"🔐 Login attempt: {email}, {password}")
        print(f"📊 Users in database: {list(users_db.keys())}")
        
        # Check if user exists and credentials match
        if email in users_db:
            user = users_db[email]
            print(f"🔍 User found: {user}")
            
            if user['password'] == password and user['type'] == user_type:
                # Login successful - set session
                session['user_id'] = email
                session['user_type'] = user_type
                session['user_name'] = user['name']
                
                print(f"✅ Login SUCCESS: {session}")
                
                # Redirect to appropriate dashboard
                if user_type == 'student':
                    return redirect('/student/dashboard')
                else:
                    return redirect('/staff/dashboard')
            else:
                print(f"❌ Password mismatch or wrong user type")
        else:
            print(f"❌ User not found in database")
        
        # Login failed
        error = "Invalid email or password!"
        return render_template('auth/login.html', error=error, user_type=user_type)
    
    return render_template('auth/login.html', user_type=user_type)

# FIXED: Enhanced signup system
@app.route('/signup/<user_type>', methods=['GET', 'POST'])
def signup(user_type):
    if request.method == 'POST':
        try:
            email = request.form['email']
            password = request.form['password']
            name = request.form['name']
            
            print(f"📝 Signup attempt - Email: {email}, Name: {name}, Type: {user_type}")
            
            # Check if user already exists
            if email in users_db:
                error = "User already exists with this email!"
                return render_template('auth/signup.html', error=error, user_type=user_type)
            
            # Create new user with additional fields based on user type
            if user_type == 'student':
                mobile = request.form.get('mobile', '')
                year = request.form.get('year', '')
                college_email = request.form.get('college_email', '')
                
                users_db[email] = {
                    'password': password,
                    'type': user_type,
                    'name': name,
                    'mobile': mobile,
                    'year': year,
                    'college_email': college_email
                }
                
                print(f"✅ Student created: {users_db[email]}")
                
            else:  # staff
                staff_id = request.form.get('staff_id', '')
                contact = request.form.get('contact', '')
                role = request.form.get('role', '')
                
                users_db[email] = {
                    'password': password,
                    'type': user_type,
                    'name': name,
                    'staff_id': staff_id,
                    'contact': contact,
                    'role': role
                }
                
                print(f"✅ Staff created: {users_db[email]}")
            
            # Auto login after signup
            session['user_id'] = email
            session['user_type'] = user_type
            session['user_name'] = name
            
            print(f"🎯 Signup SUCCESS - Session: {session}")
            print(f"📊 Total users now: {len(users_db)}")
            
            if user_type == 'student':
                return redirect('/student/dashboard')
            else:
                return redirect('/staff/dashboard')
            
        except Exception as e:
            error = f"Error during signup: {str(e)}"
            print(f"❌ Signup error: {error}")
            return render_template('auth/signup.html', error=error, user_type=user_type)
    
    return render_template('auth/signup.html', user_type=user_type)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# STUDENT PAGES
@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session or session.get('user_type') != 'student':
        return redirect('/login/student')
    
    user_info = users_db.get(session['user_id'], {})
    return render_template('student/dashboard.html', user_info=user_info)

@app.route('/student/menu')
def student_menu():
    if 'user_id' not in session:
        return redirect('/login/student')
    
    # Debug: Print menu items to console
    print("📋 Menu Items:")
    for item_id, item in menu_items.items():
        print(f"  {item_id}: {item['name']} - {item['image']}")
    
    return render_template('student/menu.html', menu_items=menu_items)

@app.route('/student/cart')
def student_cart():
    if 'user_id' not in session:
        return redirect('/login/student')
    return render_template('student/cart.html')

@app.route('/student/orders')
def student_orders():
    if 'user_id' not in session:
        return redirect('/login/student')
    return render_template('student/orders.html')

# STAFF PAGES
@app.route('/staff/dashboard')
def staff_dashboard():
    if 'user_id' not in session:
        return redirect('/login/staff')
    return render_template('staff/dashboard.html')

@app.route('/staff/add-item', methods=['GET', 'POST'])
def staff_add_item():
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return redirect('/login/staff')
    
    if request.method == 'POST':
        try:
            name = request.form['name']
            price = float(request.form['price'])
            category = request.form['category']
            description = request.form['description']
            
            # 🎯 FIXED: Handle image upload properly
            image_filename = None
            
            # Option 1: Try file upload first
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    try:
                        filename = secure_filename(file.filename)
                        unique_filename = f"{uuid.uuid4().hex}_{filename}"
                        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                        
                        # Ensure directory exists
                        os.makedirs(os.path.dirname(file_path), exist_ok=True)
                        
                        file.save(file_path)
                        image_filename = f"/static/uploads/{unique_filename}"
                        print(f"✅ Image uploaded: {image_filename}")
                    except Exception as e:
                        print(f"❌ File upload failed: {e}")
            
            # Option 2: Use image URL from form
            if not image_filename:
                image_url = request.form.get('image_url', '')
                if image_url and image_url.strip():
                    image_filename = image_url.strip()
                    print(f"✅ Using image URL: {image_filename}")
            
            # Option 3: Auto-generate image based on food name
            if not image_filename:
                image_filename = f"https://source.unsplash.com/300x200/?{name.replace(' ', ',')},food"
                print(f"✅ Auto-generated image: {image_filename}")
            
            # Create new item ID and add to menu
            item_id = str(len(menu_items) + 1)
            menu_items[item_id] = {
                'name': name,
                'price': price,
                'category': category,
                'description': description,
                'image': image_filename
            }
            
            print(f"✅ Item added successfully: {name} (₹{price})")
            print(f"🖼️ Image: {image_filename}")
            
            return redirect('/staff/manage-items')
            
        except Exception as e:
            error = f"Error adding item: {str(e)}"
            print(f"❌ Error in staff_add_item: {error}")
            return render_template('staff/add_item.html', error=error)
    
    return render_template('staff/add_item.html')
@app.route('/staff/edit-item/<item_id>', methods=['GET', 'POST'])
def staff_edit_item(item_id):
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return redirect('/login/staff')
    
    if item_id not in menu_items:
        return redirect('/staff/manage-items')
    
    if request.method == 'POST':
        try:
            name = request.form['name']
            price = float(request.form['price'])
            category = request.form['category']
            description = request.form['description']
            
            # Handle file upload
            image_filename = None
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    # Generate unique filename
                    filename = secure_filename(file.filename)
                    unique_filename = f"{uuid.uuid4().hex}_{filename}"
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                    file.save(file_path)
                    image_filename = f"/static/uploads/{unique_filename}"
                    print(f"✅ Image updated: {image_filename}")
            
            # Update menu item
            menu_items[item_id]['name'] = name
            menu_items[item_id]['price'] = price
            menu_items[item_id]['category'] = category
            menu_items[item_id]['description'] = description
            
            # Update image only if new image uploaded
            if image_filename:
                menu_items[item_id]['image'] = image_filename
            
            print(f"✅ Item updated: {name} (₹{price})")
            return redirect('/staff/manage-items')
            
        except Exception as e:
            error = f"Error updating item: {str(e)}"
            return render_template('staff/edit_item.html', item=menu_items[item_id], item_id=item_id, error=error)
    
    return render_template('staff/edit_item.html', item=menu_items[item_id], item_id=item_id)

@app.route('/staff/delete-item/<item_id>')
def staff_delete_item(item_id):
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return redirect('/login/staff')
    
    if item_id in menu_items:
        deleted_name = menu_items[item_id]['name']
        del menu_items[item_id]
        print(f"✅ Item deleted: {deleted_name}")
    
    return redirect('/staff/manage-items')

@app.route('/staff/manage-items')
def staff_manage_items():
    if 'user_id' not in session:
        return redirect('/login/staff')
    return render_template('staff/manage_items.html', menu_items=menu_items)

@app.route('/staff/orders')
def staff_orders():
    if 'user_id' not in session:
        return redirect('/login/staff')
    return render_template('staff/orders.html')

# Cart and orders storage
carts = {}
orders = {}

# NEW: Daily Sales Tracking
daily_sales = {}

# Staff Orders API
@app.route('/api/staff/orders')
def staff_get_orders():
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    print(f"📊 STAFF VIEWING ORDERS:")
    print(f"   Total orders in system: {len(orders)}")
    
    # Debug: Print all orders
    for order_id, order in orders.items():
        print(f"   📦 {order_id}: {order['student_name']} - ₹{order['total_amount']} - {order['order_date']}")
    
    return jsonify({
        'success': True, 
        'orders': orders,
        'total_orders': len(orders),
        'debug_info': f"Found {len(orders)} orders in system"
    })

# NEW: Update Delivery Status
@app.route('/api/staff/update-delivery-status', methods=['POST'])
def update_delivery_status():
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        order_id = request.json.get('order_id')
        delivery_status = request.json.get('delivery_status')
        
        if order_id in orders:
            orders[order_id]['delivery_status'] = delivery_status
            orders[order_id]['order_status'] = 'Delivered' if delivery_status == 'delivered' else 'Confirmed'
            
            # Update daily sales when order is delivered
            if delivery_status == 'delivered':
                order_date = orders[order_id]['order_date'].split(' ')[0]
                if order_date not in daily_sales:
                    daily_sales[order_date] = []
                daily_sales[order_date].append(orders[order_id])
            
            print(f"✅ Delivery status updated: {order_id} -> {delivery_status}")
            return jsonify({'success': True, 'message': 'Delivery status updated'})
        else:
            return jsonify({'success': False, 'message': 'Order not found'})
            
    except Exception as e:
        print(f"❌ Delivery status update error: {str(e)}")
        return jsonify({'success': False, 'message': f'Error updating status: {str(e)}'})

# NEW: Get Daily Sales
@app.route('/api/staff/daily-sales')
def get_daily_sales():
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        # Get today's date
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Filter today's orders
        daily_orders = {}
        daily_revenue = 0
        total_orders = 0
        
        for order_id, order in orders.items():
            order_date = order['order_date'].split(' ')[0]  # Extract date part
            if order_date == today:
                daily_orders[order_id] = order
                daily_revenue += order['total_amount']
                total_orders += 1
        
        # Calculate popular items
        popular_items = {}
        for order in daily_orders.values():
            for item in order['items']:
                item_name = item['name']
                if item_name in popular_items:
                    popular_items[item_name] += item['quantity']
                else:
                    popular_items[item_name] = item['quantity']
        
        # Sort popular items
        popular_items = dict(sorted(popular_items.items(), key=lambda x: x[1], reverse=True))
        
        return jsonify({
            'success': True,
            'daily_orders': len(daily_orders),
            'daily_revenue': daily_revenue,
            'total_orders': total_orders,
            'popular_items': popular_items,
            'orders': daily_orders
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


# Complete Orders Report
@app.route('/api/staff/generate-report')
def generate_excel_report():
    if 'user_id' not in session or session.get('user_type') != 'staff':
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    try:
        # Create Excel workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Canteen Orders Report"
        
        # Headers with styling
        headers = [
            'Order ID', 'Student Name', 'Student Email', 'Order Date',
            'Item Name', 'Quantity', 'Price', 'Total', 
            'Payment Method', 'Payment Status', 'Order Status', 'Delivery Status'
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Data rows
        row = 2
        for order_id, order in orders.items():
            for item in order.get('items', []):
                ws.cell(row=row, column=1, value=order['order_id'])
                ws.cell(row=row, column=2, value=order['student_name'])
                ws.cell(row=row, column=3, value=order['student_email'])
                ws.cell(row=row, column=4, value=order['order_date'])
                ws.cell(row=row, column=5, value=item['name'])
                ws.cell(row=row, column=6, value=item['quantity'])
                ws.cell(row=row, column=7, value=item['price'])
                ws.cell(row=row, column=8, value=item['total'])
                ws.cell(row=row, column=9, value=order['payment_method'])
                ws.cell(row=row, column=10, value=order['payment_status'])
                ws.cell(row=row, column=11, value=order['order_status'])
                ws.cell(row=row, column=12, value=order.get('delivery_status', 'Pending'))
                row += 1
        
        # Add summary statistics
        ws.cell(row=row+2, column=1, value="SUMMARY STATISTICS").font = Font(bold=True, size=14)
        ws.cell(row=row+3, column=1, value="Total Orders:")
        ws.cell(row=row+3, column=2, value=len(orders))
        ws.cell(row=row+4, column=1, value="Total Revenue:")
        total_revenue = sum(order['total_amount'] for order in orders.values())
        ws.cell(row=row+4, column=2, value=f"₹{total_revenue}")
        ws.cell(row=row+5, column=1, value="Generated On:")
        ws.cell(row=row+5, column=2, value=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Save file
        filename = f"canteen_orders_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        filepath = os.path.join('reports', filename)
        
        wb.save(filepath)
        
        print(f"📊 Excel report generated: {filename}")
        return send_file(filepath, as_attachment=True, download_name=filename)
        
    except Exception as e:
        print(f"❌ Excel report error: {str(e)}")
        return jsonify({'success': False, 'message': f'Error generating report: {str(e)}'})

# Student Cart API Routes
@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    user_id = session['user_id']
    item_id = request.json.get('item_id')
    quantity = int(request.json.get('quantity', 1))
    
    # Initialize user's cart if not exists
    if user_id not in carts:
        carts[user_id] = {}
    
    # Add item to cart
    if item_id in carts[user_id]:
        carts[user_id][item_id] += quantity
    else:
        carts[user_id][item_id] = quantity
    
    print(f"🛒 Cart updated: {user_id} - {menu_items[item_id]['name']} x{quantity}")
    return jsonify({'success': True, 'message': 'Item added to cart'})

@app.route('/api/cart/get')
def get_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    user_id = session['user_id']
    user_cart = carts.get(user_id, {})
    
    print(f"🛒 Cart data for {user_id}: {user_cart}")
    
    # Prepare cart data with item details
    cart_items = []
    total = 0
    
    for item_id, quantity in user_cart.items():
        if item_id in menu_items:
            item = menu_items[item_id]
            item_total = item['price'] * quantity
            total += item_total
            
            cart_items.append({
                'item_id': item_id,
                'name': item['name'],
                'price': item['price'],
                'quantity': quantity,
                'total': item_total,
                'image': item['image']
            })
        else:
            print(f"⚠️ Item {item_id} not found in menu_items")
    
    print(f"🛒 Final cart items: {cart_items}")
    
    return jsonify({
        'success': True, 
        'cart': cart_items, 
        'total': total
    })

@app.route('/api/cart/remove/<item_id>', methods=['DELETE'])
def remove_from_cart(item_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    user_id = session['user_id']
    
    if user_id in carts and item_id in carts[user_id]:
        del carts[user_id][item_id]
        print(f"🗑️ Item removed from cart: {item_id}")
        return jsonify({'success': True, 'message': 'Item removed from cart'})
    
    return jsonify({'success': False, 'message': 'Item not found in cart'})

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    user_id = session['user_id']
    item_id = request.json.get('item_id')
    quantity = int(request.json.get('quantity', 1))
    
    if user_id in carts and item_id in carts[user_id]:
        if quantity <= 0:
            del carts[user_id][item_id]
        else:
            carts[user_id][item_id] = quantity
        
        return jsonify({'success': True, 'message': 'Cart updated'})
    
    return jsonify({'success': False, 'message': 'Item not found in cart'})

@app.route('/api/order/place', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    user_id = session['user_id']
    user_cart = carts.get(user_id, {})
    
    print(f"🔍 ORDER PLACEMENT - User: {user_id}, Cart: {user_cart}")
    
    if not user_cart:
        return jsonify({'success': False, 'message': 'Cart is empty'})
    
    try:
        # Calculate total and prepare order items
        order_items = []
        total_amount = 0
        
        for item_id, quantity in user_cart.items():
            if item_id in menu_items:
                item = menu_items[item_id]
                item_total = item['price'] * quantity
                total_amount += item_total
                
                order_items.append({
                    'item_id': item_id,
                    'name': item['name'],
                    'price': item['price'],
                    'quantity': quantity,
                    'total': item_total
                })
        
        # Create order with delivery_status
        order_id = f'ORD{str(uuid.uuid4())[:8].upper()}'
        
        orders[order_id] = {
            'order_id': order_id,
            'student_email': user_id,
            'student_name': session['user_name'],
            'student_year': 'Student',
            'items': order_items,
            'total_amount': total_amount,
            'payment_method': 'COD',
            'payment_status': 'Pending',
            'order_status': 'Confirmed',
            'delivery_status': 'Pending',  # ADD DELIVERY STATUS
            'order_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Clear user's cart
        carts[user_id] = {}
        
        print(f"✅ ORDER PLACED: {order_id} - Delivery Status: Pending")
        return jsonify({
            'success': True, 
            'order_id': order_id, 
            'message': 'Order placed successfully!'
        })
        
    except Exception as e:
        print(f"❌ Order placement error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': f'Error placing order: {str(e)}'
        })
    
@app.route('/api/orders/get')
def get_orders():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'})
    
    user_id = session['user_id']
    user_orders = {}
    
    for order_id, order in orders.items():
        if order['student_email'] == user_id:
            user_orders[order_id] = order
    
    return jsonify({'success': True, 'orders': user_orders})
# Test route to check users
@app.route('/debug/users')
def debug_users():
    return jsonify({
        'total_users': len(users_db),
        'users': users_db
    })

# Test signup route
@app.route('/test-signup', methods=['GET', 'POST'])
def test_signup():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        user_type = request.form.get('user_type', 'student')
        
        print(f"🧪 TEST SIGNUP: {email}, {name}, {user_type}")
        
        if email in users_db:
            return "❌ User already exists!"
        
        # Create user
        users_db[email] = {
            'password': password,
            'type': user_type,
            'name': name
        }
        
        return f"✅ User created successfully! Total users: {len(users_db)}"
    
    return '''
    <form method="POST">
        <h2>Test Signup</h2>
        <input type="email" name="email" placeholder="Email" required><br>
        <input type="password" name="password" placeholder="Password" required><br>
        <input type="text" name="name" placeholder="Name" required><br>
        <select name="user_type">
            <option value="student">Student</option>
            <option value="staff">Staff</option>
        </select><br>
        <button type="submit">Sign Up</button>
    </form>
    <hr>
    <a href="/debug/users">View All Users</a>
    '''

if __name__ == '__main__':
    print("🎯 COLLEGE CANTEEN SYSTEM STARTED")
    print("📍 http://localhost:5000")
    print("")
    print("📧 TEST ACCOUNTS:")
    print("   Student: student@gmail.com / student123")
    print("   Staff: staff@gmail.com / staff123")
    print("")
    print("👥 CURRENT USERS IN DATABASE:")
    for email, user in users_db.items():
        print(f"   {email}: {user['name']} ({user['type']})")
    print("")
    app.run(debug=True)