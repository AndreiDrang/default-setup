from flask import Flask, render_template, request

from store import find_orders, load_order, load_report, validate_refund

app = Flask(__name__)


@app.get('/orders')
def orders():
    status = request.args.get('status', '')
    return render_template('orders.html', orders=find_orders(status), status=status)


@app.get('/orders/<int:number>')
def order(number):
    return render_template('order.html', order=load_order(number))


@app.route('/orders/<int:number>/refund', methods=['GET', 'POST'])
def refund(number):
    errors = validate_refund(request.form) if request.method == 'POST' else {}
    return render_template('refund.html', order=load_order(number), form=request.form, errors=errors)


@app.get('/reports/<name>')
def report(name):
    return render_template(f'reports/{name}.html', rows=load_report(name))
