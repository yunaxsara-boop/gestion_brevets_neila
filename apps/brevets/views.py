from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.notifications.models import Notifications
from .models import Brevet, DemandeBrevet, Deposant, Inventeur
from apps.users.models import Utilisateur
from .serializers import (
    BrevetSerializer,
    DemandeBrevetSerializer,
    DeposantSerializer,
    InventeurSerializer,
)


def has_group(user, name):
    return user.groups.filter(name__iexact=name).exists()


class DemandeBrevetViewSet(viewsets.ModelViewSet):
    queryset = DemandeBrevet.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_class = DemandeBrevetSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_staff or user.is_superuser:
            return DemandeBrevet.objects.all()

        if has_group(user, "responsable"):
            return DemandeBrevet.objects.all()

        if has_group(user, "directeur"):
            return DemandeBrevet.objects.all()

        return DemandeBrevet.objects.filter(id=user)

    def perform_create(self, serializer):
        user = self.request.user
        demande = serializer.save(id=user)

        # Nom complet de l'agent
        nom_complet = f"{user.prenom} {user.nom}".strip() if hasattr(user, 'prenom') and hasattr(user, 'nom') else user.username

        # Notif à l'agent
        Notifications.objects.create(
            id=user,
            message=f"Votre demande '{demande.titre}' a ete creee."
        )

        # Notif à tous les responsables
        responsables = Utilisateur.objects.filter(groups__name__iexact="responsable")
        for resp in responsables:
            Notifications.objects.create(
                id=resp,
                message=f"Nouvelle demande '{demande.titre}' soumise par {nom_complet}."
            )

    @action(detail=True, methods=['post'])
    def valider_demande(self, request, pk=None):
        if not has_group(request.user, "responsable"):
            return Response(
                {"error": "Vous n'avez pas la permission de valider une demande."},
                status=status.HTTP_403_FORBIDDEN
            )

        demande = self.get_object()
        demande.statut = "valider"
        demande.save()

        Notifications.objects.create(
            id=demande.id,
            message=f"Votre demande '{demande.titre}' a ete validee."
        )

        return Response({"message": "Demande validee avec succes."})

    @action(detail=True, methods=['post'])
    def refuser_demande(self, request, pk=None):
        if not has_group(request.user, "responsable"):
            return Response(
                {"error": "Vous n'avez pas la permission de refuser une demande."},
                status=status.HTTP_403_FORBIDDEN
            )

        demande = self.get_object()
        demande.statut = "non_valider"
        demande.save()

        Notifications.objects.create(
            id=demande.id,
            message=f"Votre demande '{demande.titre}' a ete refusee."
        )

        return Response({"message": "Demande refusee avec succes."})


class DeposantViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Deposant.objects.all()
    serializer_class = DeposantSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_staff or user.is_superuser:
            return Deposant.objects.all()

        if has_group(user, "responsable"):
            return Deposant.objects.all()

        if has_group(user, "directeur"):
            return Deposant.objects.all()

        return Deposant.objects.filter(id_demande__id=user)


class InventeurViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Inventeur.objects.all()
    serializer_class = InventeurSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_staff or user.is_superuser:
            return Inventeur.objects.all()

        if has_group(user, "responsable"):
            return Inventeur.objects.all()

        if has_group(user, "directeur"):
            return Inventeur.objects.all()

        return Inventeur.objects.filter(id_demande__id=user).distinct()


class BrevetViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Brevet.objects.all()
    serializer_class = BrevetSerializer

    def get_queryset(self):
        user = self.request.user

        if user.is_staff or user.is_superuser:
            return Brevet.objects.all()

        if has_group(user, "responsable"):
            return Brevet.objects.all()

        if has_group(user, "directeur"):
            return Brevet.objects.all()

        if has_group(user, "agent"):
            return Brevet.objects.filter(id=user)  # ← seulement ses brevets

        return Brevet.objects.filter(id=user)

    def _can_manage_brevet(self, user):
        return (
            user.is_staff
            or user.is_superuser
            or has_group(user, "agent")
            or has_group(user, "responsable")
        )

    def create(self, request, *args, **kwargs):
        if not self._can_manage_brevet(request.user):
            return Response(
                {"error": "Seul un agent peut ajouter un brevet manuellement."},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if not self._can_manage_brevet(request.user):
            return Response(
                {"error": "Seul un agent peut modifier un brevet."},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        if not self._can_manage_brevet(request.user):
            return Response(
                {"error": "Seul un agent peut modifier un brevet."},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not self._can_manage_brevet(request.user):
            return Response(
                {"error": "Seul un agent peut supprimer un brevet."},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)

    def perform_create(self, serializer):
        # ← corrigé : le bloc try/except était mal indenté avant
        brevet = serializer.save(id=self.request.user)
        try:
            if brevet.demande:
                Notifications.objects.create(
                    id=brevet.demande.id,
                    message=f"Un brevet a ete ajoute manuellement pour votre demande '{brevet.demande.titre}'."
                )
        except Exception:
            pass

    @action(detail=False, methods=['get'], url_path='demandes-disponibles')
    def demandes_disponibles(self, request):
        user = request.user

        if (user.is_staff or user.is_superuser or has_group(user, "responsable")):
            demandes = DemandeBrevet.objects.filter(
                id_brevet__isnull=True,
                statut='valider'
            )
        else:
            demandes = DemandeBrevet.objects.filter(
                brevet__isnull=True,
                statut='valider',
                id_id=user.id
            )

        data = [
            {
                "id_demande": d.id_demande,
                "titre":      d.titre,
                "num_depo":   d.num_depo,
                "date_depo":  d.date_depo,
            }
            for d in demandes
        ]
        return Response(data)