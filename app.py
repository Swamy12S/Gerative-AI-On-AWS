import boto3 
import botocore.config
import json

from datetime import datetime

def blog_generate_using_bedrock(blogtopic:str)-> str:   # created a function to generate blog using bedrock(blogtopic:str)-> str means the function takes a string as input and returns a string as output
    prompt=f"""<s>[INST]Human: Write a 200 words blog on the topic {blogtopic}    
    Assistant:[/INST]                                    # inst is a key word used in bedrock to indicate the start of a prompt
    """

    body={
        "prompt":prompt,   # this are my bedrock parameters this will have to take from Llama2 model (i was taking this is my model id i got it from aws bedrock console)
        "max_gen_len":512,
        "temperature":0.5,
        "top_p":0.9
    }

    try:    # this varaible is will be used to call my faundation model from bedrock
        bedrock=boto3.client("bedrock-runtime",region_name="us-east-1",
                             config=botocore.config.Config(read_timeout=300,retries={'max_attempts':3}))
        response=bedrock.invoke_model(body=json.dumps(body),modelId="anthropic.claude-opus-4-5-20251101-v1:0")  # calling the bedrock model

        response_content=response.get('body').read()     # read the response from bedrock
        response_data=json.loads(response_content)       # load the response data in json format
        print(response_data)
        blog_details=response_data['generation']   # generation is the  key variable to get the generated blog from the response data
        return blog_details
    except Exception as e:
        print(f"Error generating the blog:{e}")
        return ""

def save_blog_details_s3(s3_key,s3_bucket,generate_blog):     # function to save (stored) the generated blog to s3
    s3=boto3.client('s3')

    try:
        s3.put_object(Bucket = s3_bucket, Key = s3_key, Body =generate_blog )
        print("Code saved to s3")

    except Exception as e:
        print("Error when saving the code to s3")



def lambda_handler(event, context):   # it will hit when the lambda function is invoked
    # TODO implement
    event=json.loads(event['body'])
    blogtopic=event['blog_topic']  # getting the blog topic from the api gateway event body() it should give the postman body value

    generate_blog=blog_generate_using_bedrock(blogtopic=blogtopic)

    if generate_blog:
        current_time=datetime.now().strftime('%H%M%S')  # i was import datetime because i realy want to all the txt file in a way i can consider current time (hours,minutes,seconds)
        s3_key=f"blog-output/{current_time}.txt"  # s3 key where i want to save my generated blog
        s3_bucket='awsbedrockcourse34'    # s3 bucket name where i want to save my generated blog
        save_blog_details_s3(s3_key,s3_bucket,generate_blog)  # calling the function to save the blog to s3


    else:
        print("No blog was generated")

    return{                        # returning the response to the api gateway for my understand way 
        'statusCode':200,
        'body':json.dumps('Blog Generation is completed')
    }