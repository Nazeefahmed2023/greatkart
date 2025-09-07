import random
import string

def _cart_id(request):
    """
    Get or create a unique cart_id for guest users.
    Stored in session so the cart persists per user.
    """
    cart_id = request.session.get('cart_id')
    if not cart_id:
        # generate a random 10-character string
        cart_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        request.session['cart_id'] = cart_id
    return cart_id
