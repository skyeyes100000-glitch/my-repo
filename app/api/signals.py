from django.dispatch import receiver
from django.core.cache import cache
from django.db.models.signals import post_save , post_delete
from api.models import User , Product
from django.core.mail import send_mail

@receiver(post_save, sender=User, dispatch_uid= 'send_welcome_email')
def send_welcome_email(sender, instance, created, **kwargs):
    if created :
        send_mail(
            'welcome',
            'Thanks for signing up',
            'admin@gmail.com',
            [instance.email],
            fail_silently= False
        )
        EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

        

@receiver([post_save, post_delete], sender= Product)
def invalidate_product_cashe(sender, instance, **kwargs):
    print ("clearing product cashe")
    
    cache.delete_pattern('*products-list*')



