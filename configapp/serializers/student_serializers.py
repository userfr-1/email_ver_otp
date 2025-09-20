from rest_framework import serializers
from . import UserSerializer, AddUserSerializer

from ..models import *

class StudentSerializer(serializers.ModelSerializer):
    user = AddUserSerializer()
    group = serializers.PrimaryKeyRelatedField(queryset=GroupStudent.objects.all(),)

    class Meta:
        model = Student
        fields = ["id","user","group","is_line","descriptions"]

    def create(self,validated_data):
        user_db = validated_data.pop('user')
        user_db['is_active'] = True
        user_db['is_teacher'] = True
        group_db = validated_data.pop("group")
        user = User.objects.create_user(**user_db)
        student = Student.objects.create(user=user,**validated_data)
        student.group.set(group_db)

        return student
