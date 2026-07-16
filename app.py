from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_login import login_required
from flask_login import login_user, logout_user, current_user
app=Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key_here'
# database sqlite
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///cafeteria.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db=SQLAlchemy(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = "login"
#finish app and data base setup for first day
# now i will create models
from flask_login import UserMixin
from flask import request, redirect, url_for  
class User(db.Model,UserMixin):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(100),unique=True,nullable=False)
    email=db.Column(db.String(100),unique=True,nullable=False)
    password=db.Column(db.String(100),nullable=False)
    is_admin=db.Column(db.Boolean,default=False)

class Product(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(100),nullable=False)
    price=db.Column(db.Float,nullable=False)
    category=db.Column(db.String(100),nullable=False)
    image = db.Column(db.String(255))

class Order(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    total_price=db.Column(db.Float,nullable=False)
    status=db.Column(db.String(100),nullable=False,default='Pending')
    user = db.relationship('User', backref='orders')

class OrderItem(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    order_id=db.Column(db.Integer,db.ForeignKey('order.id'),nullable=False)
    product_id=db.Column(db.Integer,db.ForeignKey('product.id'),nullable=False)
    quantity=db.Column(db.Integer,nullable=False)
    order = db.relationship('Order', backref='items')
    product = db.relationship('Product')

# end of models

#day two work
from flask import render_template,redirect,url_for,flash,request
from forms import Registerform,loginform
from werkzeug.security import generate_password_hash,check_password_hash
products = [
    {"id": 1, "name": "Water", "price": 10, "image": "/static/images/water.jpg"},
    {"id": 2, "name": "Coffee", "price": 25, "image": "/static/images/coffee.jpg"},
    {"id": 3, "name": "Burger", "price": 50, "image": "/static/images/burger.jpg"},
    {"id": 4, "name": "Mango Juice", "price": 30, "image": "/static/images/mango.jpg"},
    {"id": 5, "name": "Orange Juice", "price": 28, "image": "/static/images/orange.jpg"},
    {"id": 6, "name": "Pasta", "price": 45, "image": "/static/images/pasta.jpg"},
    {"id": 7, "name": "Pizza", "price": 60, "image": "/static/images/pizza.jpg"},
    {"id": 8, "name": "Porger Fries", "price": 40, "image": "/static/images/porger_fries.jpg"},
    {"id": 9, "name": "Strawberry Juice", "price": 35, "image": "/static/images/strawberry.jpg"},
    {"id": 10, "name": "Sweet", "price": 20, "image": "/static/images/sweet.jpg"}
]
@app.route('/')
@login_required
def home():
    return render_template('home.html')

@app.route('/products')
@login_required
def products_page():
    all_products = Product.query.all()
    return render_template('products.html', products=all_products)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = loginform()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html', form=form)
@app.route('/register',methods=['GET','POST'])
def  register():
    form=Registerform()
    if form.validate_on_submit():
        hashed_password=generate_password_hash(form.password.data)
        new_user=User(username=form.username.data,email=form.email.data,password=hashed_password, is_admin=form.is_admin.data )
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful!','success')
        return redirect(url_for('login'))
    return render_template('register.html',form=form)

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=current_user.username)

@app.route('/admin')
@login_required
def  admin_panel():
    if not current_user.is_admin:
        flash('Access denied. Admins only.','danger')
        return redirect(url_for('dashboard'))
    return "welcom Admin!!"
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
if __name__ == "__main__":
    app.run(debug=True)

#day five work
from flask import session
@app.route('/products')
@login_required
def products():
    all_products=Product.query.all()
    return render_template('products.html',products=all_products)


@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    quantity = int(request.form.get('quantity', 1))
    cart = session.get('cart', {})

    product = Product.query.get_or_404(product_id)

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += quantity
    else:
        cart[str(product_id)] = {
            'id': product.id,
            'name': product.name,
            'price': product.price,
            'quantity': quantity,
            'category': product.category,
            'image': product.image
        }

    session['cart'] = cart
    flash(f"{product.name} added to cart!", "success")
    return redirect(url_for('products'))

@app.route('/admin/products')
@login_required
def admin_products():
    if not current_user.is_admin:
        flash('Access denied. Admins only.','danger')
        return redirect(url_for('dashboard'))
    all_products=Product.query.all()
    return render_template('admin_products.html',products=all_products)

@app.route('/admin/products/add', methods=['GET','POST'])
@login_required
def add_product():
    if not current_user.is_admin:
        flash('Access denied. Admins only.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form['name']
        price = float(request.form['price'])
        category = request.form['category']
        image = request.form['image']
        new_product = Product(name=name, price=price, category=category, image=image)
        db.session.add(new_product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_products'))

    return render_template('add_product.html')
@app.route('/admin/products/delete/<int:product_id>',methods=['GET','POST'])
@login_required
def delete_product(product_id):
    if not current_user.is_admin:
        flash('Access denied. Admins only.','danger')
        return redirect(url_for('dashboard'))
    product=Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!','success')
    return redirect(url_for('admin_products'))
#end of day five work 
@app.route('/cart')
@login_required
def cart():
    cart=session.get('cart',{})
    total_price=0
    for product_id,item in cart.items():
        total_price+=item['price']*item['quantity']

    return render_template('cart.html',cart=cart,total_price=total_price)

@app.route('/remove_from_cart/<int:product_id>')
@login_required
def remove_from_cart(product_id):
    cart=session.get('cart',{})
    if str(product_id) in cart:
        del cart[str(product_id)]
        session['cart']=cart
        flash('Product removed from cart!','success')
    else:
        flash('Product not found in cart!','danger')
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty!', 'danger')
        return redirect(url_for('products'))

    total_price = 0
    order = Order(user_id=current_user.id, total_price=0, status='Pending')
    db.session.add(order)
    db.session.commit()

    for product_id, item in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            total_price += product.price * item['quantity']
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=item['quantity']
            )
            db.session.add(order_item)

    order.total_price = total_price
    db.session.commit()

    session['cart'] = {}
    flash('Order placed successfully!', 'success')
    return redirect(url_for('my_orders'))

@app.route('/my_orders')
@login_required
def my_orders():
    orders=Order.query.filter_by(user_id=current_user.id).all()
    return render_template('my_order.html',orders=orders)

@app.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    order=Order.query.get_or_404(order_id)
    return render_template('order_detail.html',order=order)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/admin_panel')
@login_required
def admin_panell():
    if not current_user.is_admin:  
        flash("You are not authorized to access this page!", "danger")
        return redirect(url_for('dashboard'))

    orders = Order.query.all()  
    return render_template('admin_panel.html', orders=orders)


@app.route('/update_order_status/<int:order_id>', methods=['POST'])
@login_required
def update_order_status(order_id):
    if not current_user.is_admin:
        flash("You are not authorized to perform this action!", "danger")
        return redirect(url_for('dashboard'))
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')  
    order.status = new_status
    db.session.commit()
    flash(f"Order {order.id} status updated to {new_status}", "success")
    return redirect(url_for('admin_panel'))

@app.route('/admin/products/edit/<int:product_id>', methods=['GET','POST'])
@login_required
def edit_product(product_id):
    if not current_user.is_admin:
        flash('Access denied. Admins only.', 'danger')
        return redirect(url_for('dashboard'))

    product = Product.query.get_or_404(product_id)

    if request.method == 'POST':
        product.name = request.form['name']
        product.price = float(request.form['price'])
        product.category = request.form['category']
        product.image = request.form['image']
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_products'))

    return render_template('edit_product.html', product=product)