import os
from flask import Flask, request, jsonify
from datetime import datetime
from flasgger import Swagger

app = Flask(__name__)
swagger = Swagger(app)

# Define MCC codes for online subscriptions
SUBSCRIPTION_MCCS = {
    '4899',  # Cable, Satellite, and Other Pay Television and Radio Services
    '5735',  # Record Shops
    '5815',  # Digital Goods Media – Books, Movies, Music
    '5818',  # Digital Goods - Games
    '7372',  # Computer Programming, Data Processing, and Integrated Systems Design Services
}

@app.route("/")
def hello_world():
  """Example Hello World route."""
  name = os.environ.get("NAME", "World")
  return f"Hello {name}!"

@app.route("/analyze-transactions", methods=['POST'])
def analyze_transactions():
    """
    Analyzes a list of transactions to find recurring monthly subscriptions.
    ---    
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        description: A list of transaction objects.
        required: true
        schema:
          type: array
          items:
            type: object
            properties:
              mcc:
                type: string
                description: The MCC code of the transaction.
              merchant_info:
                type: string
                description: The name of the merchant.
              price:
                type: number
                description: The price of the transaction.
              date:
                type: string
                format: date-time
                description: The date of the transaction in ISO 8601 format.
    responses:
      200:
        description: A list of recurring subscriptions.
        schema:
          type: array
          items:
            type: object
            properties:
              merchant_info:
                type: string
              price:
                type: number
              recurrent_day:
                type: integer
      400:
        description: No transactions provided.

    """
    transactions = request.get_json()
    if not transactions:
        return jsonify({"error": "No transactions provided"}), 400

    subscriptions = {}
    for tx in transactions:
        if tx.get('mcc') in SUBSCRIPTION_MCCS:
            merchant = tx.get('merchant_info')
            if merchant not in subscriptions:
                subscriptions[merchant] = []
            subscriptions[merchant].append(tx)

    recurring_subscriptions = []
    for merchant, tx_list in subscriptions.items():
        if len(tx_list) > 1:
            tx_list.sort(key=lambda x: datetime.fromisoformat(x['date']))
            # Check for monthly recurrence between consecutive transactions
            for i in range(len(tx_list) - 1):
                date1 = datetime.fromisoformat(tx_list[i]['date'])
                date2 = datetime.fromisoformat(tx_list[i+1]['date'])

                # Check if transactions are approximately a month apart
                if 28 <= (date2 - date1).days <= 32:
                    # Check if the price is the same
                    if tx_list[i]['price'] == tx_list[i+1]['price']:
                        # Avoid adding duplicates
                        found = False
                        for sub in recurring_subscriptions:
                            if sub['merchant_info'] == merchant and sub['price'] == tx_list[i]['price']:
                                found = True
                                break
                        if not found:
                            recurring_subscriptions.append({
                                "merchant_info": merchant,
                                "price": tx_list[i]['price'],
                                "recurrent_day": date1.day,
                            })

    return jsonify(recurring_subscriptions)


if __name__ == "__main__":
  app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))
