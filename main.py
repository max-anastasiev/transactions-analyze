import os
import random
from flask import Flask, request, jsonify
from datetime import datetime, timedelta
from flasgger import Swagger
import xmltodict

app = Flask(__name__)
swagger = Swagger(app)

# Define MCC codes for online subscriptions and retail
SUBSCRIPTION_MCCS = {
    '4899',  # Cable, Satellite, and Other Pay Television and Radio Services
    '5735',  # Record Shops
    '5815',  # Digital Goods Media – Books, Movies, Music
    '5818',  # Digital Goods - Games
    '7372',  # Computer Programming, Data Processing, and Integrated Systems Design Services
}

RETAIL_MCCS = ['5411', '5812', '5813', '5912', '7538']
ALL_MCCS = list(SUBSCRIPTION_MCCS) + RETAIL_MCCS
MERCHANTS = ['Netflix', 'Spotify', 'Amazon Prime', 'Hulu', 'Disney+']


@app.route("/analyze-transactions", methods=['POST'])
def analyze_transactions():
    """
    Analyzes a list of transactions to find recurring monthly subscriptions.
    ---
    definitions:
      Transaction:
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
    consumes:
      - application/json
      - application/xml
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        description: A list of transaction objects in JSON or XML format.
        required: true
        schema:
          type: array
          items:
            $ref: '#/definitions/Transaction'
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
        description: Invalid input format (e.g., not a list, item not a dict).

    """
    content_type = request.content_type
    if content_type == 'application/json':
        transactions_data = request.get_json()
    elif content_type == 'application/xml':
        try:
            xml_data = request.data
            parsed_data = xmltodict.parse(xml_data)
            transactions_data = parsed_data['transactions']['transaction']
        except Exception as e:
            return jsonify({"error": f"Failed to parse XML: {e}"}), 400
    else:
        return jsonify({"error": "Unsupported content type"}), 415

    if not isinstance(transactions_data, list):
        return jsonify({"error": "Request body must be a list of transactions"}), 400

    # Group valid transactions by merchant
    subscriptions = {}
    for tx in transactions_data:
        if not isinstance(tx, dict) or not all(k in tx for k in ('mcc', 'merchant_info', 'price', 'date')):
            continue

        # Convert price to float for consistent processing
        try:
            tx['price'] = float(tx['price'])
        except (ValueError, TypeError):
            continue

        if tx['mcc'] in SUBSCRIPTION_MCCS:
            try:
                datetime.fromisoformat(tx['date'])
                merchant = tx['merchant_info']
                if merchant not in subscriptions:
                    subscriptions[merchant] = []
                subscriptions[merchant].append(tx)
            except (ValueError, TypeError):
                continue

    recurring_subscriptions = []
    found_subscriptions = set()

    for merchant, tx_list in subscriptions.items():
        if len(tx_list) < 2:
            continue

        tx_list.sort(key=lambda x: datetime.fromisoformat(x['date']))
        
        for i in range(len(tx_list)):
            for j in range(i + 1, len(tx_list)):
                try:
                    date1 = datetime.fromisoformat(tx_list[i]['date'])
                    date2 = datetime.fromisoformat(tx_list[j]['date'])
                    price1 = tx_list[i]['price']
                    price2 = tx_list[j]['price']

                    # Use a tolerance for price comparison to handle floating point inaccuracies
                    if 28 <= (date2 - date1).days <= 32 and abs(price1 - price2) < 0.01:
                        subscription_key = (merchant, price1)
                        if subscription_key not in found_subscriptions:
                            recurring_subscriptions.append({
                                "merchant_info": merchant,
                                "price": price1,
                                "recurrent_day": date1.day,
                            })
                            found_subscriptions.add(subscription_key)
                        break 

                except (ValueError, TypeError, KeyError):
                    continue

    return jsonify(recurring_subscriptions)

@app.route("/generate-transactions")
def generate_transactions():
    """
    Generates a list of 100 random transactions, including some recurring ones.
    ---
    produces:
      - application/json
    responses:
      200:
        description: A list of 100 random transactions.
        schema:
          type: array
          items:
            $ref: '#/definitions/Transaction'
    """
    transactions = []
    num_recurring = 3
    num_months = 4

    # Generate recurring transactions
    for _ in range(num_recurring):
        merchant = random.choice(MERCHANTS)
        price = round(random.uniform(10, 50), 2)
        mcc = random.choice(list(SUBSCRIPTION_MCCS))
        recurrent_day = random.randint(1, 28)
        start_date = datetime.now() - timedelta(days=random.randint(0, 30))

        for i in range(num_months):
            transactions.append({
                "mcc": mcc,
                "merchant_info": merchant,
                "price": price,
                "date": (start_date - timedelta(days=i*30)).replace(day=recurrent_day).isoformat()
            })
    
    # Generate random transactions
    num_random = 100 - len(transactions)
    for _ in range(num_random):
        transactions.append({
            "mcc": random.choice(ALL_MCCS),
            "merchant_info": random.choice(MERCHANTS),
            "price": round(random.uniform(5, 100), 2),
            "date": (datetime.now() - timedelta(days=random.randint(0, 365))).isoformat()
        })
    
    random.shuffle(transactions)
    return jsonify(transactions)


if __name__ == "__main__":
  app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))