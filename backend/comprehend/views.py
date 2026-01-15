from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.conf import settings
import boto3
import logging
import traceback

logger = logging.getLogger(__name__)
DEBUG = settings.DEBUG

class ExtractEntitiesView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        text = request.data.get('text')
        api_type = request.data.get('type', 'detect_entities_v2')

        if not text:
            return Response({"error": "No text provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        # AWS Comprehend Medical has a limit of 20,000 characters
        if len(text) > 20000:
            return Response({
                "error": f"Text exceeds maximum length of 20,000 characters. Current length: {len(text)}"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Get AWS credentials from settings
            aws_access_key_id = settings.AWS_ACCESS_KEY_ID
            aws_secret_access_key = settings.AWS_SECRET_ACCESS_KEY
            aws_region = settings.AWS_REGION
            
            # Validate AWS credentials are configured
            if not aws_access_key_id or not aws_secret_access_key:
                return Response({
                    "error": "AWS credentials not configured. Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables."
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Create boto3 client with credentials
            client_kwargs = {
                'region_name': aws_region
            }
            
            # Add credentials if provided
            if aws_access_key_id and aws_secret_access_key:
                client_kwargs['aws_access_key_id'] = aws_access_key_id
                client_kwargs['aws_secret_access_key'] = aws_secret_access_key
            
            client = boto3.client('comprehendmedical', **client_kwargs)

            if api_type == 'detect_entities_v2':
                result = client.detect_entities_v2(Text=text)
                return Response(result['Entities'])

            elif api_type == 'detect_phi':
                result = client.detect_phi(Text=text)
                return Response(result['Entities'])

            elif api_type == 'infer_icd10_cm':
                result = client.infer_icd10_cm(Text=text)
                return Response(result['Entities'])

            elif api_type == 'infer_rx_norm':
                result = client.infer_rx_norm(Text=text)
                return Response(result['Entities'])

            elif api_type == 'infer_snomedct':
                result = client.infer_snomedct(Text=text)
                return Response(result['Entities'])

            elif api_type == 'all':
                all_results = {}

                all_results['detect_entities_v2'] = client.detect_entities_v2(Text=text)['Entities']
                all_results['detect_phi'] = client.detect_phi(Text=text)['Entities']
                all_results['infer_icd10_cm'] = client.infer_icd10_cm(Text=text)['Entities']
                all_results['infer_rx_norm'] = client.infer_rx_norm(Text=text)['Entities']
                all_results['infer_snomedct'] = client.infer_snomedct(Text=text)['Entities']

                return Response(all_results)

            else:
                return Response({"error": "Invalid API type"}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            error_msg = str(e)
            error_type = type(e).__name__
            error_traceback = traceback.format_exc()
            
            logger.error(f"Error in extract-entities: {error_msg}")
            logger.error(error_traceback)
            
            response_data = {
                "error": error_msg,
                "error_type": error_type
            }
            
            if DEBUG:
                response_data["traceback"] = error_traceback
            
            return Response(response_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
