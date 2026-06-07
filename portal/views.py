from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import LostItem, FoundItem, ClaimRequest
from .forms import RegisterForm, LostItemForm, FoundItemForm, ClaimRequestForm


# ── Authentication ───────────────────────────────────────────────────────────────

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome.")
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


# ── Home ─────────────────────────────────────────────────────────────────────────

def home(request):
    recent_lost  = LostItem.objects.filter(status='open')[:4]
    recent_found = FoundItem.objects.filter(status='available')[:4]
    return render(request, 'portal/home.html', {
        'recent_lost':  recent_lost,
        'recent_found': recent_found,
    })


# ── Lost Items ───────────────────────────────────────────────────────────────────

def lost_list(request):
    items    = LostItem.objects.filter(status='open')
    query    = request.GET.get('q', '')
    category = request.GET.get('category', '')
    if query:
        items = items.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )
    if category:
        items = items.filter(category=category)
    return render(request, 'portal/lost_list.html', {
        'items': items, 'query': query, 'category': category
    })


def lost_detail(request, pk):
    item = get_object_or_404(LostItem, pk=pk)
    return render(request, 'portal/item_detail.html', {'item': item, 'item_type': 'lost'})


@login_required
def post_lost(request):
    if request.method == 'POST':
        form = LostItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            messages.success(request, "Lost item posted!")
            return redirect('lost_detail', pk=item.pk)
    else:
        form = LostItemForm()
    return render(request, 'portal/post_item.html', {'form': form, 'item_type': 'lost'})


@login_required
def edit_lost(request, pk):
    item = get_object_or_404(LostItem, pk=pk, user=request.user)
    if request.method == 'POST':
        form = LostItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Updated!")
            return redirect('lost_detail', pk=item.pk)
    else:
        form = LostItemForm(instance=item)
    return render(request, 'portal/post_item.html', {
        'form': form, 'item_type': 'lost', 'edit': True
    })


@login_required
def delete_lost(request, pk):
    item = get_object_or_404(LostItem, pk=pk, user=request.user)
    if request.method == 'POST':
        item.delete()
        messages.success(request, "Deleted.")
        return redirect('lost_list')
    return render(request, 'portal/confirm_delete.html', {'item': item})


# ── Found Items ──────────────────────────────────────────────────────────────────

def found_list(request):
    items    = FoundItem.objects.filter(status='available')
    query    = request.GET.get('q', '')
    category = request.GET.get('category', '')
    if query:
        items = items.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )
    if category:
        items = items.filter(category=category)
    return render(request, 'portal/found_list.html', {
        'items': items, 'query': query, 'category': category
    })


def found_detail(request, pk):
    item = get_object_or_404(FoundItem, pk=pk)
    return render(request, 'portal/item_detail.html', {'item': item, 'item_type': 'found'})


@login_required
def post_found(request):
    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            messages.success(request, "Found item posted!")
            return redirect('found_detail', pk=item.pk)
    else:
        form = FoundItemForm()
    return render(request, 'portal/post_item.html', {'form': form, 'item_type': 'found'})


@login_required
def edit_found(request, pk):
    item = get_object_or_404(FoundItem, pk=pk, user=request.user)
    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Updated!")
            return redirect('found_detail', pk=item.pk)
    else:
        form = FoundItemForm(instance=item)
    return render(request, 'portal/post_item.html', {
        'form': form, 'item_type': 'found', 'edit': True
    })


@login_required
def delete_found(request, pk):
    item = get_object_or_404(FoundItem, pk=pk, user=request.user)
    if request.method == 'POST':
        item.delete()
        messages.success(request, "Deleted.")
        return redirect('found_list')
    return render(request, 'portal/confirm_delete.html', {'item': item})


# ── Claims ───────────────────────────────────────────────────────────────────────

@login_required
def claim_item(request, item_type, pk):
    item = get_object_or_404(LostItem if item_type == 'lost' else FoundItem, pk=pk)
    if item.user == request.user:
        messages.error(request, "You can't claim your own item.")
        return redirect('home')
    if request.method == 'POST':
        form = ClaimRequestForm(request.POST, request.FILES)
        if form.is_valid():
            claim = form.save(commit=False)
            claim.claimant = request.user
            if item_type == 'lost':
                claim.lost_item = item
            else:
                claim.found_item = item
            claim.save()
            messages.success(request, "Claim submitted!")
            return redirect('my_items')
    else:
        form = ClaimRequestForm()
    return render(request, 'portal/claim_form.html', {
        'form': form, 'item': item, 'item_type': item_type
    })


@login_required
def update_claim_status(request, pk, action):
    if request.method == 'POST':
        claim = get_object_or_404(ClaimRequest, pk=pk)
        is_owner = (
            (claim.lost_item  and claim.lost_item.user  == request.user) or
            (claim.found_item and claim.found_item.user == request.user)
        )
        if is_owner and action in ['approve', 'reject']:
            claim.status = 'approved' if action == 'approve' else 'rejected'
            if action == 'approve':
                if claim.lost_item:
                    claim.lost_item.status = 'claimed'
                    claim.lost_item.save()
                if claim.found_item:
                    claim.found_item.status = 'claimed'
                    claim.found_item.save()
            claim.save()
            messages.success(request, f"Claim {action}d.")
    return redirect('my_items')


# ── My Dashboard ─────────────────────────────────────────────────────────────────

@login_required
def my_items(request):
    return render(request, 'portal/my_items.html', {
        'lost_items':      LostItem.objects.filter(user=request.user),
        'found_items':     FoundItem.objects.filter(user=request.user),
        'claims':          ClaimRequest.objects.filter(claimant=request.user),
        'received_claims': ClaimRequest.objects.filter(
            Q(lost_item__user=request.user) | Q(found_item__user=request.user)
        ),
    })
