from rest_framework import serializers
from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    brevet = serializers.SerializerMethodField()

    def get_brevet(self, obj):
        try:
            return {
                "titre":      obj.id_brevet.titre,
                "num_brevet": obj.id_brevet.num_brevet,
            }
        except Exception:
            return None

    class Meta:
        model  = Document
        fields = '__all__'
        extra_kwargs = {
            'id':      {'read_only': True},
            'fichier': {'required': False},
        }

    def validate_fichier(self, value):
        if not self.instance and not value:
            raise serializers.ValidationError("Un fichier est obligatoire lors de la création.")
        return value

    def validate(self, attrs):
        id_demande = attrs.get("id_demande")
        id_brevet  = attrs.get("id_brevet")

        if self.instance:
            id_demande = id_demande or self.instance.id_demande
            id_brevet  = id_brevet  or self.instance.id_brevet

        if not id_demande and not id_brevet:
            raise serializers.ValidationError(
                "Le document doit être lié à une DemandeBrevet ou à un Brevet."
            )
        return attrs