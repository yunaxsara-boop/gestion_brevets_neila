from django.db import models
from django.conf import settings

# --- Brevet ---
class Brevet(models.Model):
    STATUT_CHOICES = [
        ('ACCEPTER', 'ACCEPTER'),
        ('REFUSER', 'REFUSER'),
        ('EN_ATTENTE', 'EN_ATTENTE'),
    ]

    id_brevet = models.AutoField(primary_key=True)
    num_brevet = models.IntegerField()
    titre = models.CharField(max_length=1000)
    num_depo = models.IntegerField()
    date_depo = models.DateField()
    date_sortie = models.DateField(null=True, blank=True)
    titulaire = models.CharField(max_length=255)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')

    id = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='id', related_name='brevets_crees')

    def __str__(self):
        return self.titre

# --- DemandeBrevet (Must be above classes that reference it) ---
class DemandeBrevet(models.Model):
    STATUT_CHOICES = [('valider', 'valider'), ('non_valider', 'non_valider')]

    id_demande        = models.AutoField(primary_key=True)
    titre             = models.TextField(blank=True, default="")                        # ← optionnel
    nature            = models.CharField(max_length=100, blank=True, default="")        # ← optionnel
    num_depo          = models.IntegerField(null=True, blank=True)                      # ← optionnel
    date_depo         = models.DateField(null=True, blank=True)                         # ← optionnel
    pays_origine      = models.CharField(max_length=100, blank=True, default="")        # ← optionnel
    numdemande_CA     = models.IntegerField(null=True, blank=True)                      # ← optionnel
    date_CA           = models.DateField(null=True, blank=True)                         # ← optionnel
    mandataire        = models.CharField(max_length=255, blank=True, default="")        # ← optionnel
    date_pouvoir      = models.DateField(null=True, blank=True)                         # ← optionnel
    prepose_reception = models.CharField(max_length=255, blank=True, default="")
    lieu_reception    = models.CharField(max_length=255, blank=True, default="")
    date_reception    = models.DateField(null=True, blank=True)
    autre_info        = models.TextField(blank=True)
    statut            = models.CharField(max_length=20, choices=STATUT_CHOICES, default='non_valider')

    id        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='id', related_name='demandes')
    id_brevet = models.OneToOneField(Brevet, on_delete=models.SET_NULL, null=True, blank=True, db_column='id_brevet', related_name="demande")

    def __str__(self):
        return f"{self.id_demande} - {self.titre}"

# --- Deposant ---
class Deposant(models.Model):
    id_dep = models.AutoField(primary_key=True)
    nom_dep = models.CharField(max_length=100)
    prenom_dep = models.CharField(max_length=100)
    denomination = models.CharField(max_length=255)
    adresse_dep = models.CharField(max_length=255)
    nationalite = models.CharField(max_length=100)
    
    id_demande = models.ForeignKey(DemandeBrevet, on_delete=models.CASCADE, db_column='id_demande') #foreignKey au lieu de OnetoOne

    def __str__(self):
        return f"{self.nom_dep} {self.prenom_dep}"

# --- Inventeur ---
class Inventeur(models.Model):
    id_inv = models.AutoField(primary_key=True)
    nom_inv = models.CharField(max_length=100)
    prenom_inv = models.CharField(max_length=100)
    adress_inv = models.CharField(max_length=255)

    id_demande = models.ForeignKey(DemandeBrevet, related_name='inventeurs', on_delete=models.CASCADE, null=True) #manyToManyField au lieu de ForeignKey

    def __str__(self):
        return f"{self.nom_inv} {self.prenom_inv}"