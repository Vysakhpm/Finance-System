from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Q
from django.db.models.functions import Coalesce, TruncMonth
from decimal import Decimal

from .models import FinanceRecord
from .serializers import FinanceRecordSerializer
from .permissions import IsAdminUserRole, IsAnalystUserRole, IsViewerUserRole

class FinanceRecordViewSet(viewsets.ModelViewSet):
    queryset = FinanceRecord.objects.all()
    serializer_class = FinanceRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    
    filterset_fields = ['transaction_type', 'category', 'date']
    search_fields = ['category', 'notes']
    ordering_fields = ['date', 'amount']

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_permissions(self):
        if self.action == 'dashboard_summary':
            # Rely on the decorator's permission_classes
            return super().get_permissions()

        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAdminUserRole | IsAnalystUserRole]
        else:
            permission_classes = [IsAdminUserRole]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=['get'], permission_classes=[IsAdminUserRole | IsAnalystUserRole | IsViewerUserRole])
    def dashboard_summary(self, request):
        # Isolate data to the requesting user
        user_records = FinanceRecord.objects.filter(user=request.user)

        # 1. Totals (using Coalesce to return 0.00 if no records match)
        totals = user_records.aggregate(
            total_income=Coalesce(Sum('amount', filter=Q(transaction_type='income')), Decimal('0.00')),
            total_expenses=Coalesce(Sum('amount', filter=Q(transaction_type='expense')), Decimal('0.00'))
        )
        total_income = totals['total_income']
        total_expenses = totals['total_expenses']
        net_balance = total_income - total_expenses

        # 2. Category Totals
        category_totals = user_records.values('category').annotate(
            total=Sum('amount')
        ).order_by('-total')

        # 3. Monthly Trends
        monthly_trends = user_records.annotate(
            month=TruncMonth('date')
        ).values('month').annotate(
            income=Coalesce(Sum('amount', filter=Q(transaction_type='income')), Decimal('0.00')),
            expenses=Coalesce(Sum('amount', filter=Q(transaction_type='expense')), Decimal('0.00'))
        ).order_by('month')

        # 4. Recent Activity
        recent_records = user_records.order_by('-date', '-created_at')[:5]
        recent_activity_data = FinanceRecordSerializer(recent_records, many=True).data

        return Response({
            "totals": {
                "total_income": total_income,
                "total_expenses": total_expenses,
                "net_balance": net_balance
            },
            "category_totals": list(category_totals),
            "monthly_trends": list(monthly_trends),
            "recent_activity": recent_activity_data
        })
