# Flask Fashion Storefront Demo

A personal educational Flask e-commerce demo, not affiliated with any real retailer. All catalog and checkout activity is illustrative. Do not enter real payment information or reuse real passwords.

## What's inside

- **Flask 3** backend with session-based auth, cart, and flash messaging
- **Custom CSS** (no Bootstrap) with a full design-token system
- **Responsive** at 1024 / 768 / 480 px breakpoints
- **Pages:** home, category filter, product detail, login, signup, cart, profile, contact, 404
- **Accessibility:** keyboard focus rings, semantic HTML, `prefers-reduced-motion` respected

## Design system

| Token       | Value                                           |
| ----------- | ----------------------------------------------- |
| Display     | Fraunces (variable serif)                       |
| Body        | Inter                                           |
| Paper       | `#FAFAF7` — warm off-white                      |
| Ink         | `#0F0F12`                                       |
| Accent      | `#FF3F6C` — pink-red accent           |
| Radius      | `2px` (editorial near-zero)                     |
| Type scale  | Fluid `clamp()` from 0.78rem → 5.6rem           |

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>.

### Demo credentials
- **Email:** `demo@myntra.com`
- **Password:** `demo123`

Or create your own via the signup page.

## Project structure

```
myntra_clone/
├── app.py                  Flask routes, mock data, auth, cart
├── requirements.txt
├── static/
│   └── css/style.css       Design tokens + components + media queries
└── templates/
    ├── base.html           Header, footer, flash, fonts
    ├── index.html          Hero + marquee + product grid + editorial band
    ├── product.html        Detail page with size picker
    ├── login.html          Split-layout auth
    ├── signup.html         Split-layout auth
    ├── cart.html           Bag + sticky summary
    ├── profile.html        Account dashboard
    ├── contact.html        Contact form + info blocks
    └── 404.html
```

## Notes for reviewers

- Product imagery is loaded from Unsplash via direct URLs — no images are committed.
- Cart and session data live in Flask's signed-cookie session (swap for Redis in production).
- `USERS` is an in-memory dict with Werkzeug password hashing. A production system needs persistent storage, rate limiting, user verification and a proper authentication review.
- The session signing key is read from `SECRET_KEY` or generated for local use. Use a durable secret and `SESSION_COOKIE_SECURE=1` behind HTTPS in production.

## Security and testing

POST forms use session CSRF tokens; passwords are hashed, login redirects are local-only, and logout requires POST. Contact and checkout are simulations. Run `python -m unittest discover -s tests -v` after installing Flask. No production deployment is claimed.
