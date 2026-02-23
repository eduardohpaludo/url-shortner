import boto3
import os
import secrets
import string
from datetime import datetime
from botocore.exceptions import ClientError

class DynamoService:
    def __init__(self):
        self.table_name = os.getenv('DYNAMODB_TABLE', 'url_shortener')

        # Para rodar local com LocalStack ou DynamoDB Local
        endpoint_url = os.getenv("DYNAMODB_ENDPOINT")

        self.db = boto3.resource('dynamodb', region_name=os.getenv("AWS_REGION", "us-east-1"), endpoint_url=endpoint_url)
        self.client = self.db.meta.client

        # 🔥 Aguarda LocalStack subir (evita erro de conexão)
        self.wait_for_dynamodb()

        # 🔥 Cria tabela se não existir
        self.create_table_if_not_exists()

        self.table = self.db.Table(self.table_name)


    def wait_for_dynamodb(self):
        for _ in range(10):
            try:
                self.client.list_tables()
                return
            except Exception:
                sleep(2)
        raise Exception("DynamoDB não está disponível")

    def create_table_if_not_exists(self):
        existing_tables = self.client.list_tables().get('TableNames', [])

        if self.table_name not in existing_tables:
            print(f"Criando tabela {self.table_name}...")

            self.client.create_table(
                TableName=self.table_name,
                AttributeDefinitions=[
                    {"AttributeName": "short_code", "AttributeType": "S"}
                ],
                KeySchema=[
                    {"AttributeName": "short_code", "KeyType": "HASH"}
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )

            # espera tabela ficar ativa
            waiter = self.client.get_waiter('table_exists')
            waiter.wait(TableName=self.table_name)

            print("Tabela criada com sucesso.")

    def generate_short_code(self, length=6):
        chars = string.ascii_letters + string.digits
        return ''.join(secrets.choice(chars) for _ in range(length))
    
    def create_short_url(self, original_url: str):
        short_code = self.generate_short_code()
        try:
            self.table.put_item(
                Item={
                    "short_code": short_code,
                    "original_url": original_url,
                    "access_count": 0,
                    "created_at": datetime.now().isoformat()
                }
            )
        except ClientError as e:
            raise ValueError(f"Failed to create short URL: {e}")
        return short_code
    
    def get_and_increment(self, short_code: str):
        try:
            response = self.table.update_item(
                Key={'short_code': short_code},
                UpdateExpression="ADD access_count :inc",
                ExpressionAttributeValues={':inc': 1},
                ReturnValues="UPDATED_NEW"
            )

            item = self.table.get_item(Key={'short_code': short_code})

            if 'Item' not in item:
                return None

            return item['Item']

        except ClientError as e:
            raise ValueError(f"Failed to retrieve short URL: {e}")