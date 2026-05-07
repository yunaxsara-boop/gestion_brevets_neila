from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone


class Document(models.Model):
    TYPE_CHOICES = [
        ("brevet",             "Brevet"),
        ("Memoire Descriptif", "Mémoire descriptif"),
        ("demande",            "Demande"),
        ("recours",            "Recours"),
        ("paiement",           "Paiement"),
        ("autre",              "Autre"),
        ("autre_type",         "Autre Type"),
    ]

    id_document            = models.AutoField(primary_key=True)
    nom_document           = models.CharField(max_length=255)
    description            = models.TextField(default="", blank=True)
    fichier                = models.FileField(upload_to='documents/')
    date_ajout             = models.DateField(default=timezone.now, null=True, blank=True)
    date_sortie_officielle = models.DateField(null=True, blank=True)
    type_document          = models.CharField(max_length=50, choices=TYPE_CHOICES, default="brevet")
    autre_type             = models.CharField(max_length=100, blank=True, default="")

    id          = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='id')
    id_brevet   = models.ForeignKey('brevets.Brevet', on_delete=models.CASCADE, null=True, blank=True, db_column='id_brevet')
    id_demande  = models.ForeignKey('brevets.DemandeBrevet', on_delete=models.CASCADE, null=True, blank=True, db_column='id_demande')
    id_paiement = models.OneToOneField('paiements.Paiement', on_delete=models.CASCADE, null=True, blank=True, db_column='id_paiement')

    class Meta:
        verbose_name        = "Document"
        verbose_name_plural = "Documents"

    def clean(self):
        if not self.id_demande and not self.id_brevet:
            raise ValidationError(
                "Un document doit être obligatoirement lié à une Demande de Brevet ou à un Brevet."
            )

    def __str__(self):
        return self.nom_document