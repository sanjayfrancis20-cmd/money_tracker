from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
CORS(app)

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'expense.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Model
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    # type can be inferred from amount (+ve or -ve), but user asked for "credit and debit".
    # We'll treat positive as Credit, negative as Debit for simplicity in math, 
    # but let's stick to the prompt's explicit mentions if needed. 
    # Actually, standard expense tracker logic: Amount is +/-. 
    # Let's just store amount. Positive = Credit, Negative = Debit.

    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'amount': self.amount
        }

# Routes
@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    transactions = Transaction.query.all()
    return jsonify([t.to_dict() for t in transactions]), 200

@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    data = request.get_json()
    
    text = data.get('text')
    try:
        amount = float(data.get('amount'))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid amount'}), 400

    if not text:
        return jsonify({'error': 'Text is required'}), 400

    new_transaction = Transaction(text=text, amount=amount)
    db.session.add(new_transaction)
    db.session.commit()

    return jsonify(new_transaction.to_dict()), 201

@app.route('/api/transactions/<int:id>', methods=['DELETE'])
def delete_transaction(id):
    transaction = Transaction.query.get(id)
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404

    db.session.delete(transaction)
    db.session.commit()
    
    return jsonify({'message': 'Transaction deleted'}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
