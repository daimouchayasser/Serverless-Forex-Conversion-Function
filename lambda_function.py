import json
import boto3
import requests
import logging
from decimal import Decimal
from typing import Dict, Any

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize CloudWatch client
cloudwatch = boto3.client('cloudwatch')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda function to convert currency amounts using real-time exchange rates.
    
    Expected query parameters:
    - from: Source currency code (e.g., 'USD')
    - to: Target currency code (e.g., 'EUR')
    - amount: Amount to convert (e.g., '100')
    """
    
    try:
        # Extract query parameters
        query_params = event.get('queryStringParameters') or {}
        from_currency = query_params.get('from', '').upper()
        to_currency = query_params.get('to', '').upper()
        amount_str = query_params.get('amount', '')
        
        # Validate required parameters
        if not from_currency or not to_currency or not amount_str:
            return create_error_response(
                400, 
                "Missing required parameters. Please provide 'from', 'to', and 'amount' query parameters."
            )
        
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except (ValueError, TypeError):
            return create_error_response(
                400, 
                "Invalid amount. Please provide a valid positive number."
            )
        
        # Get exchange rate
        exchange_rate = get_exchange_rate(from_currency, to_currency)
        if exchange_rate is None:
            return create_error_response(
                500, 
                f"Unable to fetch exchange rate for {from_currency} to {to_currency}"
            )
        
        # Calculate converted amount
        converted_amount = amount * exchange_rate
        
        # Prepare response
        response_data = {
            'from_currency': from_currency,
            'to_currency': to_currency,
            'original_amount': float(amount),
            'exchange_rate': float(exchange_rate),
            'converted_amount': float(converted_amount),
            'timestamp': context.aws_request_id
        }
        
        # Log to CloudWatch
        log_conversion_request(response_data)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET, OPTIONS'
            },
            'body': json.dumps(response_data, indent=2)
        }
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return create_error_response(500, "Internal server error")

def get_exchange_rate(from_currency: str, to_currency: str) -> Decimal:
    """
    Fetch the latest exchange rate from a free API.
    Using exchangerate-api.com as it's free and reliable.
    """
    try:
        # If same currency, return 1
        if from_currency == to_currency:
            return Decimal('1.0')
        
        # Use exchangerate-api.com (free tier: 1500 requests/month)
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        rates = data.get('rates', {})
        
        if to_currency not in rates:
            logger.error(f"Currency {to_currency} not found in exchange rates")
            return None
        
        rate = Decimal(str(rates[to_currency]))
        logger.info(f"Exchange rate {from_currency} to {to_currency}: {rate}")
        
        return rate
        
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {str(e)}")
        return None
    except (KeyError, ValueError, TypeError) as e:
        logger.error(f"Error parsing exchange rate data: {str(e)}")
        return None

def log_conversion_request(conversion_data: Dict[str, Any]) -> None:
    """
    Log conversion request to CloudWatch with custom metrics.
    """
    try:
        # Log the conversion as a custom metric
        cloudwatch.put_metric_data(
            Namespace='ForexConversion',
            MetricData=[
                {
                    'MetricName': 'ConversionCount',
                    'Value': 1,
                    'Unit': 'Count',
                    'Dimensions': [
                        {
                            'Name': 'FromCurrency',
                            'Value': conversion_data['from_currency']
                        },
                        {
                            'Name': 'ToCurrency',
                            'Value': conversion_data['to_currency']
                        }
                    ]
                },
                {
                    'MetricName': 'ConvertedAmount',
                    'Value': conversion_data['converted_amount'],
                    'Unit': 'None',
                    'Dimensions': [
                        {
                            'Name': 'FromCurrency',
                            'Value': conversion_data['from_currency']
                        },
                        {
                            'Name': 'ToCurrency',
                            'Value': conversion_data['to_currency']
                        }
                    ]
                }
            ]
        )
        
        # Log detailed information
        logger.info(f"Conversion logged: {conversion_data['from_currency']} {conversion_data['original_amount']} -> {conversion_data['to_currency']} {conversion_data['converted_amount']} (rate: {conversion_data['exchange_rate']})")
        
    except Exception as e:
        logger.error(f"Failed to log to CloudWatch: {str(e)}")

def create_error_response(status_code: int, message: str) -> Dict[str, Any]:
    """
    Create a standardized error response.
    """
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'GET, OPTIONS'
        },
        'body': json.dumps({
            'error': message,
            'statusCode': status_code
        }, indent=2)
    }
