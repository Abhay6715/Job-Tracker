from rest_framework import serializers
from .models import Application, Company, InterviewRound


class RoundSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewRound
        fields = ["id", "application", "name", "date"]

    def validate_application(self, application):
        # Stops one user adding rounds to another user's application
        if application.user != self.context["request"].user:
            raise serializers.ValidationError("Not your application.")
        return application


class ApplicationSerializer(serializers.ModelSerializer):
    company = serializers.CharField(source="company.name", max_length=100)
    rounds = RoundSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = ["id", "company", "role", "status", "rounds"]

    def create(self, data):
        company, _ = Company.objects.get_or_create(name=data.pop("company")["name"])
        return Application.objects.create(company=company, **data)

    def update(self, instance, data):
        if "company" in data:
            instance.company, _ = Company.objects.get_or_create(name=data.pop("company")["name"])
        return super().update(instance, data)
