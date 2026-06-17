from django.db import models
from products.models import Product


class StockHistory(models.Model):

    STOCK_TYPE = (
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
        ('SALE', 'Sale'),
        ('RETURN', 'Return'),
        ('ADJUSTMENT', 'Adjustment'),
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='stock_history'
    )

    stock_type = models.CharField(max_length=20, choices=STOCK_TYPE)
    quantity = models.IntegerField()
    previous_stock = models.IntegerField()
    current_stock = models.IntegerField()
    note = models.TextField(blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.stock_type} - {self.quantity}"