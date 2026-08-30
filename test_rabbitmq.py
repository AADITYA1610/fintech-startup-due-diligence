from rabbitmq.producer import publish_ai_request
from rabbitmq.consumer import consume_ai_response


test_analysis = {
    "startup_record": {
        "company": {
            "company_name": "Test Startup"
        }
    }
}


publish_ai_request(
    question="What is the company name?",
    analysis=test_analysis,
)

print("Request published successfully.")

response = consume_ai_response()

print("Response:", response)