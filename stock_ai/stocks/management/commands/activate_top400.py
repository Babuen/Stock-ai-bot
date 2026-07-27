import logging
from django.core.cache import cache
from django.core.management.base import BaseCommand
from django.db import transaction
from stocks.models import Stock

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Deactivate non-top companies and keep approximately 400 top NSE companies active."

    def add_arguments(self, parser):
        parser.add_argument(
            "--target",
            type=int,
            default=400,
            help="Target number of active companies (default: 400).",
        )

    def handle(self, *args, **options):
        target_count = options["target"]
        self.stdout.write(f"Starting universe optimization (target active companies: ~{target_count})...")

        # ------------------------------------------------------------------
        # Tier 1: Curated list of well-known NIFTY 50, NIFTY Next 50, NIFTY 100,
        # and major high-volume large-cap Indian companies.
        # ------------------------------------------------------------------
        curated_symbols = {
            # NIFTY 50 & Top Large Cap Banking / Financials
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS",
            "BHARTIARTL.NS", "ITC.NS", "SBIN.NS", "LICI.NS", "HINDUNILVR.NS",
            "LT.NS", "BAJFINANCE.NS", "HCLTECH.NS", "MARUTI.NS", "SUNPHARMA.NS",
            "ADANIENT.NS", "KOTAKBANK.NS", "TITAN.NS", "ONGC.NS", "TATAMOTORS.NS",
            "NTPC.NS", "AXISBANK.NS", "ADANIPORTS.NS", "COALINDIA.NS", "ASIANPAINT.NS",
            "BAJAJFINSV.NS", "BAJAJ-AUTO.NS", "M&M.NS", "ULTRACEMCO.NS", "POWERGRID.NS",
            "TATASTEEL.NS", "WIPRO.NS", "LTIM.NS", "NESTLEIND.NS", "GRASIM.NS",
            "TECHM.NS", "HINDALCO.NS", "ADANIPOWER.NS", "JIOFIN.NS", "DLF.NS",
            "HAL.NS", "VBL.NS", "TRENT.NS", "EICHERMOT.NS", "SIEMENS.NS",
            "BEL.NS", "IOC.NS", "DIVISLAB.NS", "PFC.NS", "RECLTD.NS",
            "CIPLA.NS", "GAIL.NS", "AMBUJACEM.NS", "SHREECEM.NS", "TATACONSUM.NS",
            "INDUSINDBK.NS", "BPCL.NS", "GODREJCP.NS", "DRREDDY.NS", "BRITANNIA.NS",
            "HAVELLS.NS", "DABUR.NS", "SRF.NS", "SBILIFE.NS", "HDFCLIFE.NS",
            "CHOLAFIN.NS", "BANKBARODA.NS", "PNB.NS", "CANBK.NS", "UNIONBANK.NS",
            "IDFCFIRSTB.NS", "INDIGO.NS", "ZOMATO.NS", "JINDALSTEL.NS", "ABB.NS",
            "TORNTPHARM.NS", "LUPIN.NS", "AUROPHARMA.NS", "ALKEM.NS", "BIOCON.NS",
            "PIDILITIND.NS", "BERGEPAINT.NS", "MARICO.NS", "COLPAL.NS", "ICICIGI.NS",
            "SBICARD.NS", "MUTHOOTFIN.NS", "BAJAJHLDNG.NS", "BOSCHLTD.NS", "CUMMINSIND.NS",
            "TATACHEM.NS", "TATAPOWER.NS", "JSWSTEEL.NS", "SAIL.NS", "NMDC.NS",
            "VEDL.NS", "HINDZINC.NS", "NATIONALUM.NS", "PAYTM.NS", "NYKAA.NS",
            "POLICYBKR.NS", "DELHIVERY.NS", "IRCTC.NS", "RVNL.NS", "IRFC.NS",
            "MAZDOCK.NS", "COCHINSHIP.NS", "BDL.NS", "BHARATFORG.NS", "MOTHERSON.NS",
            "TUBEINVEST.NS", "SUZLON.NS", "CGPOWER.NS", "ASTRAL.NS", "SUPREMEIND.NS",
            "POLYCAB.NS", "KEI.NS", "DIXON.NS", "AMBER.NS", "SYRMA.NS",
            "KAYNES.NS", "HAPPIEST.NS", "TANLA.NS", "TATAELXSI.NS", "KPITTECH.NS",
            "SONACOMS.NS", "PERSISTENT.NS", "COFORGE.NS", "MPHASIS.NS", "CYIENT.NS",
            "ZENSARTECH.NS", "BSOFT.NS", "LODHA.NS", "OBEROIRLTY.NS", "GODREJPROP.NS",
            "PRESTIGE.NS", "PHOENIXLTD.NS", "DMART.NS", "TVSMOTOR.NS", "HEROMOTOCO.NS",
            "ASHOKLEY.NS", "ESCORTS.NS", "MRF.NS", "APOLLOTYRE.NS", "CEATLTD.NS",
            "BALKRISIND.NS", "UPL.NS", "COROMANDEL.NS", "CHAMBLFERT.NS", "PIIND.NS",
            "DEEPAKNTR.NS", "ATUL.NS", "AARTIIND.NS", "NAVINFLUOR.NS", "PAGEIND.NS",
            "BATAINDIA.NS", "RELAXO.NS", "RAYMOND.NS", "ABFRL.NS", "KALYANKJIL.NS",
            "PVRINOX.NS", "SUNTV.NS", "ZEEL.NS", "BSE.NS", "MCX.NS",
            "CDSL.NS", "CAMS.NS", "KFINTECH.NS", "IEX.NS", "HDFCAMS.NS",
            "NIPPONLIFE.NS", "UTIAMC.NS", "STARHEALTH.NS", "NIACL.NS", "GICRE.NS",
            "ACC.NS", "DALBHARAT.NS", "RAMCOCEM.NS", "JKCEMENT.NS", "CONCOR.NS",
            "TITAGARH.NS", "JUPITERIN.NS", "IRCON.NS", "RITES.NS", "UBL.NS",
            "RADICO.NS", "MCDOWELL-N.NS", "DEVYANI.NS", "WESTLIFE.NS", "JUBLFOOD.NS",
            "3MINDIA.NS", "HONAUT.NS", "SCHAEFFLER.NS", "TIMKEN.NS", "GRINDWELL.NS",
            "CARBORUNIV.NS", "THERMAX.NS", "TRIDENT.NS", "WELSPUNIND.NS", "KPRMILL.NS",
            "CENTURYTEX.NS", "VINDHYATEL.NS", "TEJASNET.NS", "HFCL.NS", "ITI.NS",
            "BLUESTARCO.NS", "VOLTAS.NS", "WHIRLPOOL.NS", "SYMPHONY.NS", "CROMPTON.NS",
            "VGUARD.NS", "FINCABLES.NS", "UNIVERSICE.NS", "CENTURYPLY.NS", "GREENPANEL.NS",
        }

        all_symbols = list(Stock.objects.values_list("symbol", flat=True))
        if not all_symbols:
            self.stdout.write(self.style.WARNING("Database has no stocks."))
            return

        selected_symbols = set(sym for sym in all_symbols if sym in curated_symbols)

        # ------------------------------------------------------------------
        # Tier 2 (Fallback Strategy):
        # Why is a fallback strategy required?
        # Database columns like Market Cap, Trading Volume, or Nifty index flags
        # are not stored on the Stock model (which only has symbol, company_name,
        # sector, is_active). If the curated Tier-1 list matches fewer than 400
        # companies in the database, we backfill using a sensible 2-step fallback:
        #
        #   1. Prioritize companies that have an explicit industry sector defined.
        #   2. Fall back to clean alphabetical order of established ticker symbols.
        # ------------------------------------------------------------------
        if len(selected_symbols) < target_count:
            # Fallback step 1: Add stocks with defined sectors
            with_sector = list(
                Stock.objects.exclude(sector="")
                .values_list("symbol", flat=True)
            )
            for sym in with_sector:
                if len(selected_symbols) >= target_count:
                    break
                selected_symbols.add(sym)

            # Fallback step 2: Add alphabetically by ticker symbol until target reached
            if len(selected_symbols) < target_count:
                remaining = sorted([s for s in all_symbols if s not in selected_symbols])
                needed = target_count - len(selected_symbols)
                selected_symbols.update(remaining[:needed])
        elif len(selected_symbols) > target_count:
            # If our curated list matched more than target_count, sort and cap cleanly
            selected_symbols = set(sorted(list(selected_symbols))[:target_count])

        # ------------------------------------------------------------------
        # Execute atomic update inside a transaction.
        # This guarantees safety, prevents duplicate data, and ensures
        # the command can be run multiple times idempotently without side effects.
        # ------------------------------------------------------------------
        with transaction.atomic():
            activated_count = Stock.objects.filter(symbol__in=selected_symbols).update(is_active=True)
            deactivated_count = Stock.objects.exclude(symbol__in=selected_symbols).update(is_active=False)

        # Invalidate application cache so UI reflects the new active universe immediately.
        cache.clear()

        total_count = Stock.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"\nSuccessfully optimized NSE active universe inside atomic transaction:\n"
                f"  • Total companies in database: {total_count}\n"
                f"  • Activated companies:         {activated_count} (~400 target)\n"
                f"  • Deactivated companies:       {deactivated_count}\n"
                f"  • Cache cleared:               Yes"
            )
        )
