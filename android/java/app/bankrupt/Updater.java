package app.bankrupt;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;

/** Parches del juego. Cada versión es una lista { ruta: [sha256, tamaño] } y los archivos se guardan por su sha256, así que
 *  un parche solo descarga lo que ha cambiado. Sin nada de Android, para poder probarlo aparte. */
final class Updater {
  interface Progress { void at(int percent); }
  /** Dónde está un archivo: en un parche (file) o dentro de la app (asset). */
  static final class Hit { File file; String asset; }
  static final long MAX = 120L * 1024 * 1024;
  static final int TRIES = 3;
  final File root, store; final int bundled; private final Map<String, String> base = new HashMap<>(), assets = new HashMap<>(); private Map<String, String> live;
  /** base: la lista de lo que viene en la app */
  Updater(File root, int bundled, JSONObject base) { this.root = root; this.bundled = bundled; store = new File(root, "f"); store.mkdirs(); for (Map.Entry<String, String> e : files(base).entrySet()) { this.base.put(e.getKey(), e.getValue()); assets.put(e.getValue(), e.getKey()); } }

  private static Map<String, String> files(JSONObject l) { Map<String, String> m = new HashMap<>(); JSONObject f = l == null ? null : l.optJSONObject("f"); if (f != null) for (Iterator<String> i = f.keys(); i.hasNext(); ) { String k = i.next(), s = f.optJSONArray(k) == null ? "" : f.optJSONArray(k).optString(0); if (s.matches("[0-9a-f]{64}")) m.put(k, s); } return m; }
  private Map<String, String> list(int v) { try { return files(new JSONObject(new String(Files.readAllBytes(new File(root, "v" + v + ".json").toPath()), StandardCharsets.UTF_8))); } catch (Exception e) { return new HashMap<>(); } }
  private boolean have(String sha) { return assets.containsKey(sha) || new File(store, sha).isFile(); }
  private boolean ok(int v) { Map<String, String> m = list(v); if (!m.containsKey("index.html")) return false; for (String s : m.values()) if (!have(s)) return false; return true; }

  /** Versión que toca abrir: la del último parche bueno, o la que viene en la app si es más nueva. */
  synchronized int current() { int v = num("actual", 0); return v > bundled && ok(v) ? v : bundled; }
  synchronized Hit find(String path) { String s = (live == null ? base : live).get(path); if (s == null) return null; Hit h = new Hit(); File f = new File(store, s); if (f.isFile()) h.file = f; else h.asset = assets.get(s); return h.file == null && h.asset == null ? null : h; }

  /** Se llama antes de abrir el juego. Si un parche no ha llegado a arrancar varias veces seguidas, se descarta. */
  synchronized void opening() {
    int v = current(); if (v != bundled) {
      int n = num("intentos", 0) + 1;
      if (n > TRIES) { put("malo", v); put("intentos", 0); int p = num("anterior", 0); put("actual", p > bundled && p < v && ok(p) ? p : 0); new File(root, "v" + v + ".json").delete(); }
      else put("intentos", n);
    }
    v = current(); live = v == bundled ? null : list(v);
  }
  /** El juego ha arrancado bien: se borra lo que ya no usa ni esta versión ni la anterior. */
  synchronized void ready() { put("intentos", 0); int v = current(), p = num("anterior", 0); Set<String> keep = new HashSet<>(list(v).values()); keep.addAll(list(p).values()); if (live != null) keep.addAll(live.values()); File[] f = root.listFiles(); if (f != null) for (File d : f) if (d.getName().matches("v\\d+\\.json") && !d.getName().equals("v" + v + ".json") && !d.getName().equals("v" + p + ".json")) d.delete(); f = store.listFiles(); if (f != null && !busy) for (File d : f) if (!keep.contains(d.getName())) d.delete(); }
  private volatile boolean busy;

  static JSONObject channel(String feed, int timeout) throws Exception { return new JSONObject(new String(read(feed + "canal.json?t=" + System.currentTimeMillis() / 60000, timeout), StandardCharsets.UTF_8)); }
  /** ¿Trae el canal un parche que valga para esta app? */
  synchronized boolean wants(JSONObject ch, int appCode) { JSONObject w = ch.optJSONObject("piezas"); if (w == null) return false; int v = w.optInt("v"); return v > current() && v != num("malo", 0) && w.optInt("minApp", 1) <= appCode; }

  void install(String feed, JSONObject ch, Progress p) throws Exception {
    JSONObject w = ch.getJSONObject("piezas"); int v = w.getInt("v"); byte[] raw = read(new URL(new URL(feed), w.getString("url")).toString(), 15000); if (!hex(MessageDigest.getInstance("SHA-256").digest(raw)).equalsIgnoreCase(w.getString("sha256"))) throw new IOException("la lista no coincide");
    JSONObject l = new JSONObject(new String(raw, StandardCharsets.UTF_8)), f = l.getJSONObject("f"); Map<String, String> m = files(l); if (!m.containsKey("index.html") || m.size() != f.length()) throw new IOException("parche incompleto");
    busy = true; try {
      Map<String, Long> need = new LinkedHashMap<>(); long all = 0, got = 0; for (Map.Entry<String, String> e : m.entrySet()) if (!have(e.getValue()) && !need.containsKey(e.getValue())) { long n = Math.max(1, f.getJSONArray(e.getKey()).optLong(1)); need.put(e.getValue(), n); all += n; } if (all > MAX) throw new IOException("demasiado grande");
      for (Map.Entry<String, Long> e : need.entrySet()) { File t = new File(root, "baja.tmp"); final long g = got, a = all, n = e.getValue(); try { fetch(new URL(new URL(feed), "f/" + e.getKey()).toString(), t, e.getKey(), q -> { if (p != null) p.at((int) ((g * 100 + n * q) / a)); }); Files.move(t.toPath(), new File(store, e.getKey()).toPath(), StandardCopyOption.REPLACE_EXISTING); } finally { t.delete(); } got += n; }
      synchronized (this) { File t = new File(root, "lista.tmp"); Files.write(t.toPath(), raw); Files.move(t.toPath(), new File(root, "v" + v + ".json").toPath(), StandardCopyOption.REPLACE_EXISTING); if (!ok(v)) throw new IOException("parche incompleto"); int old = current(); put("anterior", old > bundled ? old : 0); put("intentos", 0); put("actual", v); }
    } finally { busy = false; }
  }

  static void fetch(String url, File to, String sha, Progress p) throws Exception {
    HttpURLConnection c = open(url, 15000); long len = c.getContentLength(), got = 0; MessageDigest d = MessageDigest.getInstance("SHA-256");
    try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(to)) { byte[] b = new byte[65536]; int n, last = -1; while ((n = in.read(b)) > 0) { got += n; if (got > MAX) throw new IOException("demasiado grande"); d.update(b, 0, n); out.write(b, 0, n); int q = len > 0 ? (int) (got * 100 / len) : 0; if (q != last && p != null) p.at(last = q); } } finally { c.disconnect(); }
    if (!hex(d.digest()).equalsIgnoreCase(sha)) { to.delete(); throw new IOException("la descarga no coincide"); }
  }
  static String hex(byte[] d) { StringBuilder h = new StringBuilder(); for (byte x : d) h.append(String.format("%02x", x)); return h.toString(); }
  static byte[] read(String url, int timeout) throws IOException { HttpURLConnection c = open(url, timeout); try (InputStream in = c.getInputStream()) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n; while ((n = in.read(b)) > 0) { o.write(b, 0, n); if (o.size() > 400000) throw new IOException("demasiado grande"); } return o.toByteArray(); } finally { c.disconnect(); } }
  static HttpURLConnection open(String url, int timeout) throws IOException { HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection(); c.setConnectTimeout(timeout); c.setReadTimeout(timeout); c.setUseCaches(false); if (c.getResponseCode() != 200) { int r = c.getResponseCode(); c.disconnect(); throw new IOException("respuesta " + r); } return c; }
  /** Las notas de los juegos van a un formulario de Google y a ningún otro sitio. */
  static boolean note(String url, String body) throws IOException {
    URL u = new URL(url); if (!"https".equals(u.getProtocol()) || !"docs.google.com".equals(u.getHost()) || !u.getPath().matches("/forms/d/e/[\\w-]+/formResponse")) return false;
    HttpURLConnection c = (HttpURLConnection) u.openConnection(); c.setConnectTimeout(12000); c.setReadTimeout(12000); c.setRequestMethod("POST"); c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded;charset=UTF-8"); try (OutputStream o = c.getOutputStream()) { o.write(body.getBytes(StandardCharsets.UTF_8)); } try { return c.getResponseCode() == 200; } finally { c.disconnect(); }
  }
  static void wipe(File f) { File[] l = f.listFiles(); if (l != null) for (File x : l) wipe(x); f.delete(); }
  private int num(String k, int d) { try { return Integer.parseInt(new String(Files.readAllBytes(new File(root, k).toPath()), StandardCharsets.UTF_8).trim()); } catch (Exception e) { return d; } }
  private void put(String k, int v) { try { File t = new File(root, k + ".t"); Files.write(t.toPath(), String.valueOf(v).getBytes(StandardCharsets.UTF_8)); Files.move(t.toPath(), new File(root, k).toPath(), StandardCopyOption.REPLACE_EXISTING); } catch (IOException e) { throw new RuntimeException(e); } }
}
