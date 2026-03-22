from rest_framework import serializers
from api.models import Product, Order, OrderItem, User
from django.db import transaction

class ProductSerializer(serializers.ModelSerializer):
	class Meta:
		model = Product
		fields = (
			'id',
			'name',
			'price',
			'stock',
			'description',
		)
	def Validation_price(self, value):
		if value <= 0 :
			raise serializers.ValidationError('Price must be greater than 0.')
		
		return value
	
class OrderItemSerializer(serializers.ModelSerializer):
	product_name = serializers.CharField(source= 'product.name')
	product_price = serializers.DecimalField(source= 'product.price', max_digits=10, decimal_places=2)
	class Meta:
		model = OrderItem
		fields = ('product_name', 'quantity','product_price','item_subtotal')

class OrderSerializer(serializers.ModelSerializer):
	order_id = serializers.UUIDField(read_only = True)
	items = OrderItemSerializer(many=True , read_only= True)

	total_price = serializers.SerializerMethodField()

	def get_total_price(self,obj):
		order_items = obj.items.all()
		return sum(order_item.item_subtotal for order_item in order_items
		)
	class Meta:
		model = Order
		fields = ('order_id', 'user', 'created_at', 'status','items','total_price' )

class OrderCreateSerializer(serializers.ModelSerializer):
	class OrderItemCreateSerializer(serializers.ModelSerializer):
		class Meta:
			model = OrderItem
			fields = ('product', 'quantity'	)
	order_id = serializers.UUIDField(read_only= True)
	items = OrderItemCreateSerializer(many= True, required= False)
	
	def update(self, instance, validated_data):
		items_data = validated_data.pop('items')
		instance=  super().update(instance, validated_data)
		if not items_data is  None:
			instance.items.all().delete()    #customize ur existing items
			for item_data in items_data:
				OrderItem.objects.create(order= instance, **item_data)
		return instance


	def create(self, validated_data):
		with transaction.atomic():                 #wrap all code (no partial create)
			items_data = validated_data.pop('items')                      
			order = Order.objects.create(**validated_data)
			for item_data in items_data:
				OrderItem.objects.create(order=order ,**item_data)
			return order
		


	class Meta:
		model = Order
		fields = ('order_id','user', 'status','items')
		extra_kwargs= {
			'user' : { 'read_only': True}
		}

	
class ProductInfoSerializer(serializers.Serializer):
	products = ProductSerializer(many = True)
	count = serializers.IntegerField()
	max_price = serializers.FloatField() 


class UserSerializer(serializers.ModelSerializer):
	class Meta:
		model = User
		fields = ( "username", "is_superuser","is_staff","is_active","user_permissions") 
		#exclude= '__all__' 
