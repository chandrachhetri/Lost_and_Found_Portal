from django.db import models
from django.contrib.auth.models import User

CATEGORY_CHOICES = [
    ('electronics', 'Electronics'),
    ('clothing', 'Clothing'),
    ('documents', 'Documents'),
    ('keys', 'Keys'),
    ('bags', 'Bags'),
    ('jewelry', 'Jewelry'),
    ('other', 'Other'),
]


class LostItem(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('claimed', 'Claimed'),
        ('closed', 'Closed'),
    ]
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lost_items')
    title       = models.CharField(max_length=200)
    description = models.TextField()
    category    = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    location    = models.CharField(max_length=200)
    date_lost   = models.DateField()
    image       = models.ImageField(upload_to='lost/', blank=True, null=True)
    contact     = models.CharField(max_length=100)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[LOST] {self.title}"

    class Meta:
        ordering = ['-created_at']


class FoundItem(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('claimed', 'Claimed'),
        ('returned', 'Returned'),
    ]
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='found_items')
    title       = models.CharField(max_length=200)
    description = models.TextField()
    category    = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    location    = models.CharField(max_length=200)
    date_found  = models.DateField()
    image       = models.ImageField(upload_to='found/', blank=True, null=True)
    contact     = models.CharField(max_length=100)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[FOUND] {self.title}"

    class Meta:
        ordering = ['-created_at']


class ClaimRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    claimant    = models.ForeignKey(User, on_delete=models.CASCADE, related_name='claims')
    lost_item   = models.ForeignKey(LostItem, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='claims')
    found_item  = models.ForeignKey(FoundItem, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='claims')
    message     = models.TextField(help_text="Describe how this item belongs to you")
    proof_image = models.ImageField(upload_to='proofs/', blank=True, null=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Claim by {self.claimant.username} — {self.status}"
