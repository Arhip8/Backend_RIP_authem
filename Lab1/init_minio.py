import boto3
from botocore.client import Config
import time

def init_minio():
    # Настройка клиента
    s3 = boto3.client(
        's3',
        endpoint_url='http://minio:9000',
        aws_access_key_id='minio',
        aws_secret_access_key='minio123',
        config=Config(signature_version='s3v4')
    )
    
    # Создаем бакет если он не существует
    try:
        s3.create_bucket(Bucket='images')
        print('Bucket created successfully')
    except Exception as e:
        if 'BucketAlreadyOwnedByYou' in str(e):
            print('Bucket already exists')
        else:
            print(f'Error creating bucket: {e}')
    
    # Настраиваем публичный доступ
    try:
        s3.put_bucket_policy(
            Bucket='images',
            Policy='''{
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"AWS": "*"},
                        "Action": "s3:GetObject",
                        "Resource": "arn:aws:s3:::images/*"
                    }
                ]
            }'''
        )
        print('Bucket policy set to public')
    except Exception as e:
        print(f'Error setting bucket policy: {e}')

if __name__ == "__main__":
    # Ждем готовности MinIO
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        try:
            # Попытка импортировать requests для проверки доступности MinIO
            import requests
            response = requests.get('http://minio:9000/minio/health/live', timeout=2)
            if response.status_code == 200:
                print("MinIO is ready")
                break
        except Exception:
            print('Waiting for MinIO to be ready...')
            time.sleep(2)
            attempt += 1
    else:
        print("MinIO did not become ready in time")
        exit(1)
    
    # Инициализируем MinIO
    init_minio()