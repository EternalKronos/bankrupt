package app.bankrupt;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.zip.*;
import org.json.*;

/** Parches del juego: cada uno es una carpeta numerada. Sin nada de Android, para poder probarlo aparte. */
final class Updater {
  interface Progress { void at(int percent); }
  static final long MAX = 80L * 1024 * 1024;
  static final int TRIES = 3;
  final File root; final int bundled;
  Updater(File root, int bundled) { this.root = root; this.bundled = bundled; root.mkdirs(); }

  /** Versión que toca abrir: la del último parche bueno, o la que viene en la app si es más nueva. */
  synchronized int current() { int v = num("actual", 0); return v > bundled && ok(v) ? v : bundled; }
  File dir() { int v = current(); return v > bundled ? new File(root, "v" + v) : null; }
  private boolean ok(int v) { return new File(root, "v" + v + "/index.html").isFile(); }

  /** Se llama antes de abrir el juego. Si un parche no ha llegado a arrancar varias veces seguidas, se descarta. */
  synchronized void opening() {
    int v = current(); if (v == bundled) return;
    int n = num("intentos", 0) + 1;
    if (n > TRIES) { put("malo", v); put("intentos", 0); int p = num("anterior", 0); put("actual", p > bundled && p < v && ok(p) ? p : 0); wipe(new File(root, "v" + v)); }
    else put("intentos", n);
  }
  /** El juego ha arrancado bien. */
  synchronized void ready() { put("intentos", 0); int v = current(), p = num("anterior", 0); File[] f = root.listFiles(); if (f != null) for (File d : f) if (d.isDirectory() && !d.getName().equals("v" + v) && !d.getName().equals("v" + p)) wipe(d); }

  static JSONObject channel(String feed, int timeout) throws Exception {
    HttpURLConnection c = open(feed + "canal.json?t=" + System.currentTimeMillis() / 60000, timeout);
    try (InputStream in = c.getInputStream()) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n; while ((n = in.read(b)) > 0) { o.write(b, 0, n); if (o.size() > 200000) throw new IOException("canal demasiado grande"); } return new JSONObject(o.toString("UTF-8")); } finally { c.disconnect(); }
  }
  /** ¿Trae el canal un parche que valga para esta app? */
  synchronized boolean wants(JSONObject ch, int appCode) { JSONObject w = ch.optJSONObject("juego"); if (w == null) return false; int v = w.optInt("v"); return v > current() && v != num("malo", 0) && w.optInt("minApp", 1) <= appCode; }

  void install(String feed, JSONObject ch, Progress p) throws Exception {
    JSONObject w = ch.getJSONObject("juego"); int v = w.getInt("v"); File zip = new File(root, "parche.zip"), tmp = new File(root, "tmp"), dst = new File(root, "v" + v);
    try {
      fetch(new URL(new URL(feed), w.getString("url")).toString(), zip, w.getString("sha256"), p); wipe(tmp); tmp.mkdirs(); unzip(zip, tmp);
      if (!new File(tmp, "index.html").isFile()) throw new IOException("parche incompleto");
      synchronized (this) { wipe(dst); if (!tmp.renameTo(dst)) throw new IOException("no se pudo guardar"); int old = current(); put("anterior", old > bundled ? old : 0); put("intentos", 0); put("actual", v); }
    } finally { zip.delete(); wipe(tmp); }
  }

  static void fetch(String url, File to, String sha, Progress p) throws Exception {
    HttpURLConnection c = open(url, 15000); long len = c.getContentLength(), got = 0; MessageDigest d = MessageDigest.getInstance("SHA-256");
    try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(to)) { byte[] b = new byte[65536]; int n, last = -1; while ((n = in.read(b)) > 0) { got += n; if (got > MAX) throw new IOException("demasiado grande"); d.update(b, 0, n); out.write(b, 0, n); int q = len > 0 ? (int) (got * 100 / len) : 0; if (q != last && p != null) p.at(last = q); } } finally { c.disconnect(); }
    StringBuilder h = new StringBuilder(); for (byte x : d.digest()) h.append(String.format("%02x", x));
    if (!h.toString().equalsIgnoreCase(sha)) { to.delete(); throw new IOException("la descarga no coincide"); }
  }
  static HttpURLConnection open(String url, int timeout) throws IOException { HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection(); c.setConnectTimeout(timeout); c.setReadTimeout(timeout); c.setUseCaches(false); if (c.getResponseCode() != 200) { int r = c.getResponseCode(); c.disconnect(); throw new IOException("respuesta " + r); } return c; }

  static void unzip(File zip, File to) throws IOException {
    String base = to.getCanonicalPath() + File.separator; long total = 0;
    try (ZipInputStream z = new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))) { ZipEntry e; byte[] b = new byte[65536]; while ((e = z.getNextEntry()) != null) { File f = new File(to, e.getName()); if (!f.getCanonicalPath().startsWith(base)) throw new IOException("ruta no válida"); if (e.isDirectory()) { f.mkdirs(); continue; } f.getParentFile().mkdirs(); try (OutputStream o = new FileOutputStream(f)) { int n; while ((n = z.read(b)) > 0) { total += n; if (total > MAX * 2) throw new IOException("demasiado grande"); o.write(b, 0, n); } } } }
  }
  static void wipe(File f) { File[] l = f.listFiles(); if (l != null) for (File x : l) wipe(x); f.delete(); }
  private int num(String k, int d) { try { return Integer.parseInt(new String(Files.readAllBytes(new File(root, k).toPath()), StandardCharsets.UTF_8).trim()); } catch (Exception e) { return d; } }
  private void put(String k, int v) { try { File t = new File(root, k + ".t"); Files.write(t.toPath(), String.valueOf(v).getBytes(StandardCharsets.UTF_8)); Files.move(t.toPath(), new File(root, k).toPath(), StandardCopyOption.REPLACE_EXISTING); } catch (IOException e) { throw new RuntimeException(e); } }
}
