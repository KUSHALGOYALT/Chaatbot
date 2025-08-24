from rest_framework.views import APIView
from rest_framework.response import Response
from .utils import get_chatbot_response

class ChatbotQueryView(APIView):
    def post(self, request):
        query = request.data.get("query")
        if not query:
            return Response({"error": "Query is required."}, status=400)
        answer = get_chatbot_response(query)
        return Response({"answer": answer})
