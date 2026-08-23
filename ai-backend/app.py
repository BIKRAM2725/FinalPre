from fastapi import FastAPI
from pydantic import BaseModel

import pandas as pd
import numpy as np
import joblib

from datetime import datetime

app = FastAPI()


model = joblib.load(
    "xgboost_price_model.pkl"
)

encoders = joblib.load(
    "label_encoders.pkl"
)


class ProductInput(BaseModel):
    product: dict


def encode(col, value):

    le = encoders.get(col)

    if not le:
        return 0

    value = str(value)

    if value in le.classes_:

        return int(
            le.transform([value])[0]
        )

    return 0


@app.post("/predict")

def predict(data: ProductInput):

    product = data.product


    current_price = float(
        product.get("currentPrice", 0)
    )

    mrp = float(
        product.get("mrp", current_price)
    )

    rating = float(
        product.get("rating", 4.0)
    )

    review_count = float(
        product.get("reviewCount", 500)
    )

    discount_percent = 0

    if mrp > 0:

        discount_percent = (
            (
                mrp - current_price
            )
            / mrp
        ) * 100

  
    dt = datetime.now()

    is_weekend = (
        1 if dt.weekday() >= 5 else 0
    )

    history = product.get(
        "history",
        []
    )

    prices = []

    for item in history:

        try:

            prices.append(
                float(item["price"])
            )

        except:
            pass

    # AVOID DUPLICATE LAST PRICE

    if (
        len(prices) == 0
        or prices[-1] != current_price
    ):

        prices.append(current_price)

    avg_price = current_price

    min_price = current_price

    max_price = current_price

    trend = 0

    volatility = 0


    if len(prices) > 0:

        avg_price = np.mean(prices)

        min_price = np.min(prices)

        max_price = np.max(prices)

        volatility = np.std(prices)

    if len(prices) >= 2:

        trend = (
            prices[-1]
            - prices[-2]
        )



    row = {

        "price":
            current_price,

        "discount_percent":
            discount_percent,

        "quantity_sold":
            100,

        "rating":
            rating,

        "review_count":
            review_count,

        "product_category":
            encode(
                "product_category",
                product.get(
                    "category",
                    "Electronics"
                )
            ),

        "customer_region":
            encode(
                "customer_region",
                "India"
            ),

        "payment_method":
            encode(
                "payment_method",
                "UPI"
            ),

        "platform":
            encode(
                "platform",
                product.get(
                    "source",
                    "amazon"
                )
            ),

        "is_sale_event":
            0,

        "event_type":
            encode(
                "event_type",
                "regular"
            ),

        "is_weekend":
            is_weekend,

        "year":
            dt.year,

        "month":
            dt.month,

        "day":
            dt.day,

        "weekday":
            dt.weekday()
    }

    feature_order = [

        "price",

        "discount_percent",

        "quantity_sold",

        "rating",

        "review_count",

        "product_category",

        "customer_region",

        "payment_method",

        "platform",

        "is_sale_event",

        "event_type",

        "is_weekend",

        "year",

        "month",

        "day",

        "weekday"
    ]

    input_df = pd.DataFrame(

        [[row[f] for f in feature_order]],

        columns=feature_order
    )

    predicted_price = float(
        model.predict(input_df)[0]
    )

    future_price = (

        predicted_price * 0.2

        +

        avg_price * 0.5

        +

        current_price * 0.3
    )

    if trend < 0:

        future_price -= (
            abs(trend) * 0.3
        )

    elif trend > 0:

        future_price += (
            trend * 0.2
        )

    min_allowed = (
        current_price * 0.8
    )

    max_allowed = (
        current_price * 1.2
    )

    future_price = max(

        min_allowed,

        min(
            future_price,
            max_allowed
        )
    )

    difference = (
        current_price
        - future_price
    )


    if difference > 100:

        recommendation = "WAIT"

    else:

        recommendation = "BUY NOW"


    drop_percent = 0

    if current_price > 0:

        drop_percent = (

            abs(difference)

            / current_price

        ) * 100


    if drop_percent > 15:

        probability = "90%"

    elif drop_percent > 10:

        probability = "75%"

    elif drop_percent > 5:

        probability = "60%"

    else:

        probability = "35%"

    if recommendation == "WAIT":

        reason = (

            f"Recent price trend suggests "
            f"a possible drop of around "
            f"₹{round(abs(difference),2)} "
            f"in upcoming days."

        )

    else:

        reason = (

            "Current pricing appears stable "
            "based on historical and live data."

        )

    return {

        "success": True,

        "futurePrice":
            round(future_price, 2),

        "recommendation":
            recommendation,

        "dropProbability":
            probability,

        "expectedDropPercent":
            round(drop_percent, 2),

        "avgHistoricalPrice":
            round(avg_price, 2),

        "lowestHistoricalPrice":
            round(min_price, 2),

        "highestHistoricalPrice":
            round(max_price, 2),

        "priceTrend":
            round(trend, 2),

        "volatility":
            round(volatility, 2),

        "reason":
            reason
    }