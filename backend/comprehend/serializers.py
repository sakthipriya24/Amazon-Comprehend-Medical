from rest_framework import serializers
from .models import Patient, MedicalNote

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'

class MedicalNoteSerializer(serializers.ModelSerializer):
    patient_name = serializers.ReadOnlyField(source='patient.name')  # helpful for frontend display

    class Meta:
        model = MedicalNote
        fields = '__all__'
