# Case File 7: Wallet Flow

Root detection made it into the release build because someone asked
"can't people fake purchases if the app's rooted?" The honest answer
was that none of that mattered -- the receipt validation endpoint
already had its own problem, one that had nothing to do with root at
all. It just never checked whether it had already been paid.
