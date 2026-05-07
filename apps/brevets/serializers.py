from rest_framework import serializers
from .models import DemandeBrevet, Deposant, Inventeur, Brevet
from apps.documents.serializers import DocumentSerializer
from apps.documents.models import Document

class DeposantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deposant
        fields = '__all__'


class InventeurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventeur
        fields = '__all__'

class BrevetSerializer(serializers.ModelSerializer):
    titre_demande_liee = serializers.SerializerMethodField()
    inventeur          = serializers.SerializerMethodField()
    deposant           = serializers.SerializerMethodField()

    def get_titre_demande_liee(self, obj):
        try:
            return obj.demande.titre
        except Exception as e:
            print("ERREUR get_titre_demande_liee:", e)
            return None

    def get_inventeur(self, obj):
        try:
            inventeurs = obj.demande.inventeurs.all()
            return InventeurSerializer(inventeurs, many=True).data
        except:
            return []

    def get_deposant(self, obj):
        try:
            deposants = obj.demande.deposant_set.all()
            return DeposantSerializer(deposants, many=True).data
        except:
            return []

    documents = DocumentSerializer(source="document_set", many=True, read_only=True)

    class Meta:
        model = Brevet
        fields = '__all__'
        extra_kwargs = {
            'id_brevet': {'read_only': True},
            'id':        {'read_only': True},
            'user':      {'read_only': True},
        }

    def validate(self, attrs):
        date_depo   = attrs.get("date_depo")
        date_sortie = attrs.get("date_sortie")
        if date_depo and date_sortie and date_sortie < date_depo:
            raise serializers.ValidationError(
                "La date de sortie ne peut pas etre anterieure a la date de depot."
            )
        return attrs


class DemandeBrevetSerializer(serializers.ModelSerializer):
    num_brevet        = serializers.SerializerMethodField()
    createur_username = serializers.SerializerMethodField(read_only=True)
    createur_id       = serializers.SerializerMethodField(read_only=True)
    createur_role     = serializers.SerializerMethodField(read_only=True)
    documents         = serializers.SerializerMethodField(read_only=True)

    def get_num_brevet(self, obj):
        try:
            return obj.id_brevet.num_brevet
        except:
            return None

    def get_createur_username(self, obj):
        return obj.id.username if obj.id else "—"

    def get_createur_id(self, obj):
        return obj.id.id if obj.id else None

    def get_createur_role(self, obj):
        try:
            groups = obj.id.groups.values_list("name", flat=True)
            if "agent" in groups:
                return "agent"
            if "responsable" in groups:
                return "responsable"
            if "directeur" in groups:
                return "directeur"
            if obj.id.is_superuser or obj.id.is_staff:
                return "admin"
            return "autre"
        except:
            return None

    def get_documents(self, obj):
        docs    = Document.objects.filter(id_demande=obj)
        request = self.context.get('request')
        result  = []
        for doc in docs:
            fichier_url = None
            if doc.fichier:
                fichier_url = (
                    request.build_absolute_uri(doc.fichier.url)
                    if request else doc.fichier.url
                )
            result.append({
                "id_document":   doc.id_document,
                "nom_document":  doc.nom_document,
                "type_document": doc.type_document,
                "date_ajout":    str(doc.date_ajout),
                "fichier_url":   fichier_url,
                "fichier_nom":   doc.fichier.name.split("/")[-1] if doc.fichier else None,
            })
        return result

    deposant  = DeposantSerializer(source="deposant_set", read_only=True, many=True)
    inventeur = InventeurSerializer(source="inventeurs",  read_only=True, many=True)

    class Meta:
        model = DemandeBrevet
        fields = '__all__'
        extra_kwargs = {
            'id':            {'read_only': True},
            'statut':        {'read_only': True},
            # ← champs rendus optionnels
            'titre':         {'required': False, 'allow_blank': True},
            'nature':        {'required': False, 'allow_blank': True},
            'num_depo':      {'required': False, 'allow_null': True},
            'date_depo':     {'required': False, 'allow_null': True},
            'pays_origine':  {'required': False, 'allow_blank': True},
            'numdemande_CA': {'required': False, 'allow_null': True},
            'date_CA':       {'required': False, 'allow_null': True},
            'mandataire':    {'required': False, 'allow_blank': True},
            'date_pouvoir':  {'required': False, 'allow_null': True},
        }

    def validate(self, attrs):
        date_depo      = attrs.get("date_depo")
        date_reception = attrs.get("date_reception")
        if date_depo and date_reception and date_reception < date_depo:
            raise serializers.ValidationError(
                "La date de reception ne peut pas etre anterieure a la date de depot."
            )
        return attrs