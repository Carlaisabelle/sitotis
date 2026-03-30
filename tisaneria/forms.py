from .models import TisaneriaUser, Tisana, Segnalazione
from django import forms
from django.core.exceptions import ValidationError

# Form per creare BARISTA (richiamato nelle views; solo per owner)
class TisaneriaUserCreaBarista(forms.ModelForm):
    password1 = forms.CharField(label="Password: ", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Ripeti password: ", widget=forms.PasswordInput)

    class Meta:
        model = TisaneriaUser
        fields = ['username', 'email'] # Solo quelli che utente deve compilare!

    def clean(self):
        self.cleaned_data = super().clean() # Così controlla e convalida i dati della classe madre
        # Ora, però, devo controllare che le password siano giuste, per cui me le devo andare a prendere dal dizionario cleaned_data
        # (dizionario che viene creato in automatico all'invocazione di clean() e che si chiama cleaned_data di default)
        self.password1 = self.cleaned_data.get("password1")
        self.password2 = self.cleaned_data.get("password2")
        if self.password1 and self.password2 and self.password1 != self.password2:
            raise ValidationError("Le password non coincidono. Riprova!")
        return self.cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.ruolo = 'BA'
        user.primo_cambio_password = True

        if commit:
            # Qua ci posso poi mettere il Signals!
            user.save()
        return user

# Form per creare CUSTOMER (richiamato nelle views; visibile ai customer che si vogliono registrare)
class TisaneriaUserCreaCustomer(forms.ModelForm):
    password1 = forms.CharField(label="Password ", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Ripeti password ", widget=forms.PasswordInput)

    class Meta:
        model = TisaneriaUser
        fields = ['username', 'email'] # Solo quelli che utente deve compilare!

    def clean(self):
        self.cleaned_data = super().clean() # Così controlla e convalida i dati della classe madre
        # Ora, però, devo controllare che le password siano giuste, per cui me le devo andare a prendere dal dizionario cleaned_data
        # (dizionario che viene creato in automatico all'invocazione di clean() e che si chiama cleaned_data di default)
        self.password1 = self.cleaned_data.get("password1")
        self.password2 = self.cleaned_data.get("password2")
        if self.password1 and self.password2 and self.password1 != self.password2:
            raise ValidationError("Le password non coincidono. Riprova!")
        return self.cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.ruolo = 'CU'

        if commit:
            # Qua ci posso poi mettere il Signals!
            user.save()
        return user
    
class TisanaForm(forms.ModelForm):
    class Meta:
        model = Tisana
        fields = ['nome_commerciale', 'marca', 'nome', 'scadenza', 'gradi_inf', 'tempo_inf', 'tipo', 'quanto', 'descrizione', 'prezzo']
    def save(self, *args, **kwargs):
        return super().save(*args, **kwargs)
    
class SegnalazioneForm(forms.ModelForm):
    class Meta:
        model = Segnalazione
        fields = ['messaggio',]
    def save(self, *args, **kwargs):
        return super().save(*args, **kwargs)