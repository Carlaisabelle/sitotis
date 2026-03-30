from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from .models import TisaneriaUser, Tisana, Segnalazione
from .forms import TisaneriaUserCreaBarista as Barista, TisaneriaUserCreaCustomer as Customer, TisanaForm as UnaTisana, SegnalazioneForm as Messaggio


def errore403(request, exception):
    """
    Gestisce l'errore 403 (tentativo di accesso a una pagina senza che se ne abbiano i permessi).
    Restituisce una pagina con un messaggio e il link alla homepage.
    """
    return render(request, 'tisaneria/errore403.html', status=403)

def index(request):
    """
    Collegamento alla homepage.
    """
    return render(request, 'tisaneria/index.html')

def menu(request):
    """
    Collegamento al semplice menù tisane, che può consultare qualunque utente senza login.
    """
    tisane = Tisana.objects.all()
    return render(request, 'tisaneria/menu.html', {'tisane': tisane})

def check_owner(user) -> bool:
    """
    Funzione di test che controlla se l'utente ha il ruolo OW ('Owner').
    Restituisce True (e permette di "passare" il test di @user_passes_test) se l'utente ha ruolo 'OW'; altrmenti, restituisce False e "fallisce" il test (errore 403).
    """
    if user.ruolo == 'OW':
        return True
    return False
    
def check_barista(user) -> bool:
    """
    Funzione di test che controlla se l'utente ha il ruolo BA ('Barista').
    Restituisce True (e permette di "passare" il test di @user_passes_test) se l'utente ha ruolo 'BA'; altrmenti, restituisce False e "fallisce" il test (errore 403).
    """
    if user.ruolo == 'BA':
        return True
    return False

def check_staff_tisaneria(user) -> bool:
    """
    Funzione di test che controlla se l'utente ha un ruolo "di lavoro" all'interno della tisaneria ('BA' per il barista, 'OW' per il proprietario).
    Restituisce True (e permette di "passare" il test di @user_passes_test) se l'utente ha ruolo 'OW' o 'BA'; altrmenti, restituisce False e "fallisce" il test (errore 403).
    """
    if user.ruolo in ['OW', 'BA']:
        return True
    return False

def creaCustomer(request):
    """
    Funzione collegata al pulsante nella homepage e che permette di creare un utente di livello 'CU' ('Customer').
    """
    if request.method == "POST":
        form = Customer(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Operazione effettuata con successo!')
            return redirect('profilo')
    else:
        form = Customer()
    return render(request, "tisaneria/crea-profilo.html", {"form": form})

@login_required
def catalogo(request):
    """
    Collegamento alla pagina con le tisane in cui ci sono informazioni in più; visibile solo dopo login.
    """
    tisane = Tisana.objects.all()
    return render(request, 'tisaneria/catalogo.html', {'tisane': tisane})

@login_required
def profilo(request):
    """
    Pagina che può vedere ogni utente per gestire il proprio profilo.
    """
    return render(request, 'tisaneria/profilo.html')
    
@login_required
@user_passes_test(check_owner)
def personale(request):
    """
    Funzione che permette SOLO agli utenti con ruolo 'OW' ('Owner') di creare o eliminare un utente con ruolo 'BA'.
    """
    baristi = TisaneriaUser.objects.filter(ruolo='BA')
    form = Barista()
    if request.method == "POST":
        if "azione" in request.POST and request.POST['azione'] == 'crea-barista':
            form = Barista(request.POST)
            if form.is_valid():
                form.save()
            messages.success(request, 'Operazione effettuata con successo!')
            return redirect('personale')
        elif "azione" in request.POST and request.POST['azione'] == 'rimuovi-barista':
            TisaneriaUser.objects.filter(id=request.POST.get('barista_id'), ruolo='BA').delete()
            messages.success(request, 'Operazione effettuata con successo!')
            return redirect('personale')
        else:
            form = Barista()
    return render(request, "tisaneria/personale.html", {"form": form, "baristi": baristi})

@login_required
@user_passes_test(check_owner)
def magazzino(request):
    """
    Funzione riservata agli utenti con ruolo 'OW' ('Owner') che permette di aggiungere una nuova tisana nella tabella 'Tisana' del database.
    """
    tisane = Tisana.objects.all()
    form = UnaTisana()
    if request.method == 'POST':
        if "azione" in request.POST and request.POST['azione'] == 'crea-tisana':
            if request.method == 'POST':
                form = UnaTisana(request.POST)
                if form.is_valid():
                    form.save()
                messages.success(request, 'Operazione effettuata con successo!')
                return redirect('magazzino')
            return redirect('magazzino')
        # elif "azione" in request.POST and request.POST['azione'] == 'modifica-tisana':
        #     Tisana.objects.filter(id=request.POST.get('tisana.id')).update()
        elif "azione" in request.POST and request.POST['azione'] == 'rimuovi-tisana':
            Tisana.objects.filter(id=request.POST.get('tisana_id')).delete()
            messages.success(request, 'Operazione effettuata con successo!')
            return redirect ('magazzino')
    return render (request, 'tisaneria/magazzino.html', {'form': form, 'tisane': tisane})

@login_required
@user_passes_test(check_staff_tisaneria)
def retrobottega(request):
    """
    Collegamento al "retrobottega", accessibile sia da utenti 'OW' che da clienti 'BA'; permette a tutti di prendere una tisana (o qualche grammo di tisana) dall'inventario.
    """
    tisane = Tisana.objects.all()
    messaggio = ""
    
    if request.method == 'POST':
        tis_id = request.POST.get("tis_ordinata")
        input_quanto = request.POST.get('preso')

        if not tis_id:
            messaggio = "Per favore, seleziona una tisana!"
        else:
            try:
                # 1. Recuperiamo prima l'oggetto dal database
                tis_presa = Tisana.objects.get(id=tis_id)

                # 2. Gestione valore di default basata sul tipo corretto ('B')
                if input_quanto and input_quanto.strip():
                    quantita = input_quanto
                else:
                    # Usiamo Tisana.BUS (che vale 'B') per coerenza con il modello
                    quantita = 1 if tis_presa.tipo == Tisana.BUS else 5
                # 3. Chiamata al metodo del modello
                tis_presa.usa_tisana(quantita)
                messages.success(request, 'Operazione effettuata con successo!')
            except ValidationError:
                messaggio = "Quantità non disponibile in magazzino!"
                
    return render(request, 'tisaneria/retrobottega.html', {'tisane': tisane, 'messaggio': messaggio})

@login_required
@user_passes_test(check_barista)
def segnalazione(request):
    """
    Funzione riservata agli utenti con ruolo 'BA' ('Barista') che permette di aggiungere una segnalazione alla tabella 'Segnalazione' del database.
    Queste segnalazioni sono in sola lettura: una volta inviate non si possono modificare, né eliminare.
    """
    form = Messaggio()
    autore = request.user
    if request.method == 'POST':
        form = Messaggio(request.POST)
        if form.is_valid():
            nuova_segnalazione = form.save(commit=False)
            nuova_segnalazione.autore = request.user
            nuova_segnalazione.save()
            messages.success(request, 'Operazione effettuata con successo!')
            return redirect('segnalazione')
    segnalazioni = Segnalazione.objects.filter(autore=request.user)
    return render(request, 'tisaneria/segnalazione.html', {'segnalazioni': segnalazioni, 'form': form, 'autore': autore})

@login_required
@user_passes_test(check_owner)
def segnalazioni_baristi(request):
    """
    Funzione riservata agli utenti con ruolo 'OW' ('Owner') che permette di visualizzare lo storico di tutte 
    le segnalazioni inviate dai baristi, ordinate cronologicamente dalla più recente.
    """
    segnalazioni = Segnalazione.objects.all().order_by('-nota_del')
    return render(request, 'tisaneria/area-segnalazioni.html', {
        'segnalazioni': segnalazioni
    })

@login_required
def cancella_profilo(request):
    """
    Permette a un utente con ruolo 'CU' (Customer) di eliminare 
    il proprio account dal database.
    """
    if request.method == 'POST' and request.user.ruolo == 'CU':
        utente = request.user
        utente.delete()
        return redirect('index')
    return redirect('profilo')