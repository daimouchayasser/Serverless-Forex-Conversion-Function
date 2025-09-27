# Serverless Forex Conversion Function

A serverless AWS Lambda function that converts currency amounts using real-time exchange rates. The function is triggered by API Gateway HTTP requests and logs conversion data to CloudWatch.

## Features

- **Real-time Exchange Rates**: Fetches latest exchange rates from exchangerate-api.com
- **RESTful API**: Simple GET endpoint with query parameters
- **CloudWatch Logging**: Comprehensive logging and custom metrics
- **CORS Support**: Cross-origin resource sharing enabled
- **Error Handling**: Robust error handling with meaningful error messages
- **Monitoring**: CloudWatch dashboard for monitoring conversions

## API Endpoint

```
GET /convert?from={currency}&to={currency}&amount={number}
```

### Parameters

- `from` (required): Source currency code (ISO 4217 format, e.g., 'USD')
- `to` (required): Target currency code (ISO 4217 format, e.g., 'EUR')
- `amount` (required): Amount to convert (positive number)

### Example Usage

```bash
# Convert 100 USD to EUR
curl "https://your-api-id.execute-api.region.amazonaws.com/dev/convert?from=USD&to=EUR&amount=100"

# Convert 50 EUR to GBP
curl "https://your-api-id.execute-api.region.amazonaws.com/dev/convert?from=EUR&to=GBP&amount=50"
```

### Response Format

```json
{
  "from_currency": "USD",
  "to_currency": "EUR",
  "original_amount": 100.0,
  "exchange_rate": 0.85,
  "converted_amount": 85.0,
  "timestamp": "12345678-1234-1234-1234-123456789012"
}
```

## Prerequisites

- AWS CLI configured with appropriate permissions
- AWS SAM CLI installed
- Python 3.11+
- Docker (for local testing)

## Installation & Deployment

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Serverless-Forex-Conversion-Function
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Build the SAM Application

```bash
sam build
```

### 4. Deploy to AWS

```bash
# Deploy to dev environment
sam deploy --guided

# Or deploy to specific stage
sam deploy --parameter-overrides Stage=prod
```

The `--guided` flag will prompt you for:
- Stack name
- AWS Region
- Parameter overrides
- IAM role confirmation

### 5. Get the API URL

After deployment, the API URL will be displayed in the outputs. You can also find it in the AWS Console under API Gateway.

## Local Development & Testing

### 1. Local Testing with SAM

```bash
# Start local API
sam local start-api

# Test the endpoint
curl "http://localhost:3000/convert?from=USD&to=EUR&amount=100"
```

### 2. Unit Testing

```bash
# Install test dependencies
pip install pytest pytest-mock

# Run tests
pytest tests/
```

## Monitoring & Logs

### CloudWatch Logs

- **Log Group**: `/aws/lambda/forex-conversion-{stage}`
- **Retention**: 14 days
- **Log Level**: INFO

### Custom Metrics

The function logs custom metrics to CloudWatch:

- `ConversionCount`: Number of conversions per currency pair
- `ConvertedAmount`: Total amount converted per currency pair

### CloudWatch Dashboard

A dashboard is automatically created with:
- Lambda function metrics (invocations, errors, duration)
- Currency conversion counts by pair
- Real-time monitoring capabilities

## Architecture

```
Internet → API Gateway → Lambda Function → Exchange Rate API
                    ↓
                CloudWatch Logs
                    ↓
                CloudWatch Metrics
```

## Supported Currencies

The function supports all currencies available through the exchangerate-api.com service, including:

- Major currencies: USD, EUR, GBP, JPY, CAD, AUD, CHF, CNY
- Cryptocurrencies: BTC, ETH, LTC
- And many more...

## Error Handling

The function handles various error scenarios:

- **400 Bad Request**: Missing or invalid parameters
- **500 Internal Server Error**: API failures, parsing errors, or unexpected issues

### Common Error Responses

```json
{
  "error": "Missing required parameters. Please provide 'from', 'to', and 'amount' query parameters.",
  "statusCode": 400
}
```

## Cost Optimization

- **Lambda**: Pay per request (very cost-effective for low to medium traffic)
- **API Gateway**: Pay per API call
- **CloudWatch**: Minimal cost for logs and metrics
- **Exchange Rate API**: Free tier (1500 requests/month)

## Security Considerations

- No API keys required for basic usage
- CORS enabled for web applications
- Input validation and sanitization
- Error messages don't expose sensitive information

## Troubleshooting

### Common Issues

1. **"Unable to fetch exchange rate"**
   - Check internet connectivity
   - Verify currency codes are valid
   - Check if the exchange rate API is available

2. **"Invalid amount"**
   - Ensure amount is a positive number
   - Check for non-numeric characters

3. **CORS errors**
   - Verify the API Gateway CORS configuration
   - Check browser developer tools for specific CORS issues

### Debugging

Enable debug logging by setting the `LOG_LEVEL` environment variable to `DEBUG` in the SAM template.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review CloudWatch logs
3. Open an issue in the repository
