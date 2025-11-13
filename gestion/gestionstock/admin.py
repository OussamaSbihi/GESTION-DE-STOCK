from django.contrib import admin
from .models import Phone
from .models import Order, OrderItem

admin.site.register(Phone)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_price', 'created_at', 'is_approved')
    list_filter = ('is_approved',)
    actions = ['approve_orders']

    def get_queryset(self, request): # affiche fct non acceptee
        qs = super().get_queryset(request)
        return qs.filter(is_approved=False)

    @admin.action(description="Approve selected orders and update stock")
    def approve_orders(self, request, queryset):  
        for order in queryset:
            if not order.is_approved:
                can_approve = True
                for item in order.items.all():
                    if item.quantity > item.phone.quantity:
                        can_approve = False
                        break

                if can_approve:
                    for item in order.items.all():
                        phone = item.phone
                        phone.quantity -= item.quantity
                        phone.save()
                    order.is_approved = True
                    order.save()
                else:
                    self.message_user(
                        request,
                        f"Cannot approve order #{order.id}: not enough stock.",
                        level='error'
                    )


