from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import StockHistory
from .serializers import StockHistorySerializer


class StockHistoryViewSet(viewsets.ModelViewSet):
    queryset = StockHistory.objects.all().order_by('-id')
    serializer_class = StockHistorySerializer
    permission_classes = [IsAuthenticated]