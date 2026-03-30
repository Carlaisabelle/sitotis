from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractUser
from django.conf import settings
from django.core.exceptions import ValidationError

class TisaneriaUser(AbstractUser):
    RUOLI = [
        ('SU', 'Superadmin'),
        ('OW', 'Proprietario'),
        ('BA', 'Barista'),
        ('CU', 'Customer'),
    ]

    email = models.EmailField(unique=True)
    ruolo = models.CharField(max_length=2, choices=RUOLI, default='CU')
    # must_change_password = models.BooleanField(default=False)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return f'Creato profilo "{self.get_ruolo_display()}" per utente con username {self.username}.'

class Ingrediente(models.Model):
    """
    In questa classe: gli ingredienti delle tisane; collegamento many-to-many con le tisane.
    """
    nome = models.CharField(max_length=100)

    def __str__(self):
        return f"Ingrediente: {self.nome}"
    

class Tisana(models.Model):
    """
    In questa classe: definizione della classe per le tisane (che verranno poi mostrate nel catalogo).
    """
    BUS = 'B'
    SFU = 'S'

    TIPO_CHOICES = [
        (BUS, 'Bustine'),
        (SFU, 'Sfusa'),
    ]
    nome_commerciale = models.CharField(max_length=100)
    marca = models.CharField(max_length=100)
    nome = models.CharField(max_length=100)
    scadenza = models.DateField(null=True, blank=True)
    gradi_inf = models.PositiveSmallIntegerField(null=True, blank=True)
    tempo_inf = models.PositiveSmallIntegerField(null=True, blank=True)
    tipo = models.CharField(
        max_length = 1,
        choices = TIPO_CHOICES
    )
    quanto = models.PositiveSmallIntegerField()
    descrizione = models.CharField(max_length=200)
    prezzo = models.DecimalField(max_digits=10, decimal_places=2)
    # ingredienti = models.ManyToManyField('Ingrediente', null=True, blank=True)
    # azione = models.CharField(max_length=50)

    def usa_tisana(self, preso = 5):
        preso = int(preso)
        tisana_tot = self.quanto - preso
        if tisana_tot <= 0 or preso > self.quanto:
            raise ValidationError
        else:
            self.quanto = tisana_tot
            self.save()
    
    def __str__(self):
        tipo_leggibile = "in bustine" if self.tipo == "B" else "sfusa"
        unita = "bustine" if self.tipo == "B" else "grammi"
        return f"Tisana {self.nome} (tisana {tipo_leggibile}); disponibilità: {self.quanto} {unita}; prezzo: € {self.prezzo}."

class Segnalazione(models.Model):
    """
    In questa classe: definizione delle note (segnalazioni) che un utente di livello \"barista\" può inviare nella tabella apposita e che l'utente di livello \"owner\" può leggere (ma non può modificare)
    """
    autore = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True)
    messaggio = models.TextField()
    nota_del = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Inviata segnalazione il {self.nota_del.strftime("%d/%m/%Y alle h %H:%M")}: "{self.messaggio}".'

class LogMovimento(models.Model):
    """
    In questa classe: definizione "manuale" dei log che terranno traccia di quello che avviene nella app.
    """
    AGGIUNTA_TIS = 'AT'
    RIMOSSA_TIS = 'RT'
    USATA_TIS = 'UT'
    FINITA_TIS = 'FT'
    # SCADUTA_TIS = 'ST'
    SEGNALAZIONE = 'SE'
    
    AZIONE_CHOICES = [
        (AGGIUNTA_TIS, 'Aggiunta tisana al catalogo'),
        (RIMOSSA_TIS, 'Rimossa tisana dal catalogo'),
        (USATA_TIS, 'Usata tisana'),
        (FINITA_TIS, 'Finita tisana'),
        # (SCADUTA_TIS, 'Scaduta tisana'),
        (SEGNALAZIONE, 'Inviata segnalazione'),
        ]
    
    timestamp = models.DateTimeField(auto_now_add=True)
    azione = models.CharField(
        max_length = 2,
        choices = AZIONE_CHOICES
        )
    messaggio = models.CharField(max_length=100)
    
    def __str__(self):
        return f'Rilevato movimento alle {self.timestamp.strftime("%H:%M")} del {self.timestamp.strftime("%d%m%Y")}: {self.messaggio}'