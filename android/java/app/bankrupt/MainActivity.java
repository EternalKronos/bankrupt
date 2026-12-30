package app.bankrupt;

import android.app.*;
import android.content.*;
import android.content.pm.PackageInstaller;
import android.graphics.*;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import java.util.concurrent.*;
import org.json.JSONObject;

public class MainActivity extends Activity {
  static final String HOST = "bankrupt.localhost", HOME = "https://" + HOST + "/index.html", INSTALL = "app.bankrupt.INSTALAR";
  WebView web; FrameLayout frame; LinearLayout splash; TextView msg; ProgressBar bar; Updater up; JSONObject channel;
  final Handler ui = new Handler(Looper.getMainLooper()); final ExecutorService io = Executors.newSingleThreadExecutor();
  final ExecutorService mail = Executors.newSingleThreadExecutor(); volatile boolean booted, staged; boolean opened; long lastCheck; float top, bottom; int served;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b); up = new Updater(new File(getFilesDir(), "piezas"), Config.WEB, lista()); io.execute(() -> Updater.wipe(new File(getFilesDir(), "juego")));
    Window w = getWindow(); w.setStatusBarColor(0); w.setNavigationBarColor(0);
    if (Build.VERSION.SDK_INT >= 30) { w.setDecorFitsSystemWindows(false); w.getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS; }
    else { w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION); if (Build.VERSION.SDK_INT >= 28) w.getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES; }
    if (Build.VERSION.SDK_INT >= 29) w.setNavigationBarContrastEnforced(false);
    frame = new FrameLayout(this); frame.setBackgroundColor(0xFF0A0A0D); setContentView(frame); makeWeb(); makeSplash();
    frame.setOnApplyWindowInsetsListener((v, i) -> {
      int t, m, l, r, k = 0;
      if (Build.VERSION.SDK_INT >= 30) { Insets s = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout()); t = s.top; m = s.bottom; l = s.left; r = s.right; k = i.getInsets(WindowInsets.Type.ime()).bottom; }
      else { t = i.getSystemWindowInsetTop(); m = i.getSystemWindowInsetBottom(); l = i.getSystemWindowInsetLeft(); r = i.getSystemWindowInsetRight(); }
      float d = getResources().getDisplayMetrics().density; top = t / d; bottom = m / d; web.setPadding(0, 0, 0, 0); FrameLayout.LayoutParams p = (FrameLayout.LayoutParams) web.getLayoutParams(); p.setMargins(l, 0, r, Math.max(0, k)); web.setLayoutParams(p); insets(); return i;
    });
    if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::back);
    /* si no hay red o tarda, se entra igual */
    ui.postDelayed(() -> { if (!opened && channel == null) openGame(); }, 2600); ui.postDelayed(() -> { if (!opened) openGame(); }, 15000); check(true);
  }

  JSONObject lista() { try (InputStream in = getAssets().open("www/lista.json")) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); return new JSONObject(o.toString("UTF-8")); } catch (Exception e) { return new JSONObject(); } }

  void makeWeb() {
    web = new WebView(this); web.setBackgroundColor(0xFF0A0A0D); web.setOverScrollMode(View.OVER_SCROLL_NEVER); web.setVerticalScrollBarEnabled(false); web.setHapticFeedbackEnabled(false); web.setOnLongClickListener(v -> !(web.getHitTestResult().getType() == WebView.HitTestResult.EDIT_TEXT_TYPE));
    WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100); s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
    web.addJavascriptInterface(new Bridge(), "Nativo"); web.setWebChromeClient(new WebChromeClient());
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) { Uri u = q.getUrl(); return HOST.equals(u.getHost()) ? serve(u.getPath()) : new WebResourceResponse("text/plain", "utf-8", 403, "No", null, new ByteArrayInputStream(new byte[0])); }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest q) { if (HOST.equals(q.getUrl().getHost())) return false; try { startActivity(new Intent(Intent.ACTION_VIEW, q.getUrl())); } catch (Exception e) { } return true; }
      @Override public void onPageFinished(WebView v, String u) { insets(); }
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { frame.removeView(web); web.destroy(); makeWeb(); booted = false; opened = false; openGame(); return true; }
    });
    frame.addView(web, 0, new FrameLayout.LayoutParams(-1, -1));
  }

  WebResourceResponse serve(String path) {
    String p = path == null || path.equals("/") ? "index.html" : path.substring(1); InputStream in = null;
    try { Updater.Hit k = up.find(p); if (k != null) in = k.file != null ? new FileInputStream(k.file) : getAssets().open("www/" + k.asset, AssetManagerMode); } catch (IOException e) { in = null; }
    java.util.Map<String, String> h = new java.util.HashMap<>(); h.put("Cache-Control", "no-store");
    if (in == null) return new WebResourceResponse("text/plain", "utf-8", 404, "No encontrado", h, new ByteArrayInputStream(new byte[0]));
    String x = p.substring(p.lastIndexOf('.') + 1), m = x.equals("html") ? "text/html" : x.equals("js") ? "text/javascript" : x.equals("css") ? "text/css" : x.equals("json") ? "application/json" : x.equals("mp3") ? "audio/mpeg" : x.equals("woff2") ? "font/woff2" : x.equals("png") ? "image/png" : x.equals("jpg") ? "image/jpeg" : x.equals("webp") ? "image/webp" : x.equals("svg") ? "image/svg+xml" : x.equals("glb") ? "model/gltf-binary" : "application/octet-stream";
    boolean text = m.startsWith("text") || m.equals("application/json"); return new WebResourceResponse(m, text ? "utf-8" : null, 200, "OK", h, in);
  }
  static final int AssetManagerMode = android.content.res.AssetManager.ACCESS_STREAMING;

  void makeSplash() {
    float d = getResources().getDisplayMetrics().density; splash = new LinearLayout(this); splash.setOrientation(LinearLayout.VERTICAL); splash.setGravity(Gravity.CENTER); splash.setBackgroundColor(0xFF0A0A0D); splash.setClickable(true);
    ImageView i = new ImageView(this); try (InputStream s = getAssets().open("marca.png")) { i.setImageBitmap(BitmapFactory.decodeStream(s)); } catch (IOException e) { } splash.addView(i, new LinearLayout.LayoutParams((int) (250 * d), (int) (90 * d)));
    bar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal); bar.setVisibility(View.INVISIBLE); LinearLayout.LayoutParams p = new LinearLayout.LayoutParams((int) (190 * d), (int) (20 * d)); p.topMargin = (int) (22 * d); splash.addView(bar, p);
    msg = new TextView(this); msg.setTextColor(0xFFC4BAB0); msg.setTextSize(15); msg.setGravity(Gravity.CENTER); splash.addView(msg, new LinearLayout.LayoutParams(-1, (int) (40 * d))); frame.addView(splash, new FrameLayout.LayoutParams(-1, -1));
  }

  void openGame() { if (opened) return; opened = true; booted = false; up.opening(); served = up.current(); staged = false; web.clearCache(true); web.loadUrl(HOME); ui.postDelayed(this::hideSplash, 9000); }
  void hideSplash() { if (splash.getVisibility() != View.VISIBLE) return; splash.animate().alpha(0).setDuration(350).withEndAction(() -> splash.setVisibility(View.GONE)); }
  void reopen() { splash.animate().cancel(); splash.setAlpha(1); splash.setVisibility(View.VISIBLE); bar.setVisibility(View.INVISIBLE); msg.setText(""); opened = false; openGame(); }
  void insets() { web.evaluateJavascript("document.documentElement.style.setProperty('--t','" + top + "px');document.documentElement.style.setProperty('--b','" + bottom + "px')", null); }
  void tell(String type, Object o) { ui.post(() -> { if (booted) web.evaluateJavascript("window.onNativo&&onNativo(" + JSONObject.quote(type) + "," + (o == null ? "null" : o.toString()) + ")", null); }); }

  /** Mira el canal. Al arrancar aplica el parche antes de entrar; con el juego abierto lo deja preparado. */
  void check(boolean starting) {
    lastCheck = SystemClock.elapsedRealtime(); io.execute(() -> {
      try {
        JSONObject c = Updater.channel(Config.FEED, starting ? 2400 : 8000); channel = c; boolean want = up.wants(c, Config.CODE);
        if (want) { if (!opened) ui.post(() -> { bar.setVisibility(View.VISIBLE); msg.setText("Descargando novedades"); }); up.install(Config.FEED, c, q -> ui.post(() -> bar.setProgress(q))); }
        ui.post(() -> { if (!opened) openGame(); else if (up.current() != served) { staged = true; tell("parche", null); } else if (!starting) tell("aldia", null); });
        JSONObject a = c.optJSONObject("app"); if (a != null && a.optInt("code") > Config.CODE) { while (!booted) Thread.sleep(300); tell("app", JSONObject.quote(a.optString("nombre"))); }
      } catch (Exception e) { ui.post(() -> { if (!opened) openGame(); else if (!starting) tell("sinred", null); }); }
    });
  }

  /** App nueva: se descarga, se comprueba y Android pide confirmación. */
  void installApp() {
    io.execute(() -> { File f = new File(getCacheDir(), "app.apk"); try {
      JSONObject a = channel.getJSONObject("app"); Updater.fetch(new java.net.URL(new java.net.URL(Config.FEED), a.getString("url")).toString(), f, a.getString("sha256"), q -> tell("bajando", q));
      PackageInstaller pi = getPackageManager().getPackageInstaller(); PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL); sp.setAppPackageName(getPackageName()); int id = pi.createSession(sp);
      try (PackageInstaller.Session s = pi.openSession(id)) { try (OutputStream o = s.openWrite("app", 0, f.length()); InputStream in = new FileInputStream(f)) { byte[] b = new byte[65536]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); s.fsync(o); } Intent i = new Intent(this, MainActivity.class).setAction(INSTALL); s.commit(PendingIntent.getActivity(this, id, i, PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0)).getIntentSender()); }
    } catch (Exception e) { tell("falloapp", null); } finally { f.delete(); } });
  }
  @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); if (!INSTALL.equals(i.getAction())) return; int s = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE); if (s == PackageInstaller.STATUS_PENDING_USER_ACTION) { Intent c = i.getParcelableExtra(Intent.EXTRA_INTENT); if (c != null) startActivity(c); } else if (s != PackageInstaller.STATUS_SUCCESS) tell("falloapp", null); }

  void back() { if (!booted) { finish(); return; } web.evaluateJavascript("window.atras?atras():false", r -> { if (!"true".equals(r)) moveTaskToBack(true); }); }
  @Override public void onBackPressed() { back(); }
  @Override protected void onPause() { super.onPause(); web.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); if (opened && SystemClock.elapsedRealtime() - lastCheck > 15 * 60000L) check(false); }
  @Override protected void onDestroy() { io.shutdownNow(); mail.shutdown(); web.destroy(); super.onDestroy(); }

  /** Lo que el juego puede pedirle a la app. La página solo carga archivos propios. */
  class Bridge {
    @JavascriptInterface public void listo() { up.ready(); ui.post(() -> { booted = true; insets(); ui.postDelayed(MainActivity.this::hideSplash, 250); if (staged) tell("parche", null); }); }
    @JavascriptInterface public int app() { return Config.CODE; }
    @JavascriptInterface public String nombre() { return Config.NAME; }
    @JavascriptInterface public void aplicar() { ui.post(MainActivity.this::reopen); }
    @JavascriptInterface public void buscar() { ui.post(() -> check(false)); }
    @JavascriptInterface public void instalar() { installApp(); }
    /** nota de un juego: la dirección del formulario la pone el juego, pero solo valen formularios de Google */
    @JavascriptInterface public void nota(String id, String url, String body) { if (body == null || body.length() > 20000) return; mail.execute(() -> { boolean ok = false; try { ok = Updater.note(url, body); } catch (Exception e) { } tell(ok ? "nota" : "nonota", JSONObject.quote(id)); }); }
    /** toque en la mano: 0 suave, 1 normal, 2 fuerte */
    @JavascriptInterface public void vibra(int k) { ui.post(() -> { int c = k > 1 ? HapticFeedbackConstants.LONG_PRESS : k > 0 ? HapticFeedbackConstants.VIRTUAL_KEY : Build.VERSION.SDK_INT >= 27 ? HapticFeedbackConstants.TEXT_HANDLE_MOVE : HapticFeedbackConstants.CLOCK_TICK; frame.performHapticFeedback(c); }); }
  }
}
