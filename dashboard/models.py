from django.db import models

# Create your models here.
class CompanySetting(models.Model):
    company_name = models.CharField(max_length=200)
    logo = models.ImageField(upload_to='company/', blank=True, null=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    gst_number = models.CharField(max_length=30, blank=True, null=True)
    address = models.TextField()
    invoice_prefix = models.CharField(max_length=20, default='INV')
    terms_conditions = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.company_name