package io.github.atomicgarou.strafelink;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.webkit.*;
import android.widget.Toast;
import android.widget.FrameLayout;
import java.io.*;
import java.nio.charset.StandardCharsets;

public final class MainActivity extends Activity {
    // This origin identifies only the packaged page. No HTTP server runs on the phone.
    private static final String ROOT = "http://127.0.0.1:8765/";
    private static final int SAVE = 21, OPEN = 22;
    private WebView view;
    private byte[] page;
    private byte[] pending;
    private ValueCallback<Uri[]> chooser;

    private void fullscreen() {
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION);
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        // Let Android draw and focus an inexpensive first frame before cold WebView startup.
        final FrameLayout root = new FrameLayout(this);
        final View loading = new View(this);
        loading.setBackgroundColor(Color.rgb(10, 16, 25));
        root.addView(loading);
        setContentView(root);
        fullscreen();
        root.post(new Runnable() {
            @Override public void run() {
                root.postOnAnimation(new Runnable() {
                    @Override public void run() {
                        if (!isFinishing() && !isDestroyed()) openController(root, loading);
                    }
                });
            }
        });
    }

    private void openController(final FrameLayout root, final View loading) {
        try (InputStream in = getAssets().open("controller.html");
                ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) != -1) out.write(buf, 0, n);
            page = out.toByteArray();
        } catch (IOException ex) {
            Toast.makeText(this, "Controller page missing", Toast.LENGTH_LONG).show();
            finish();
            return;
        }
        view = new WebView(this);
        // Avoid waiting for a display frame to deliver movement. Keep the
        // WebView in charge of dispatching the original multi-touch stream.
        view.setOnTouchListener(new View.OnTouchListener() {
            @Override public boolean onTouch(View v, MotionEvent event) {
                if (event.getActionMasked() == MotionEvent.ACTION_DOWN) {
                    v.requestUnbufferedDispatch(event);
                }
                return false;
            }
        });
        // Chromium may give native hold feedback before the page cancels
        // contextmenu. Keep text selection and paste available in form fields.
        view.setHapticFeedbackEnabled(false);
        view.setOnLongClickListener(new View.OnLongClickListener() {
            @Override public boolean onLongClick(View v) {
                WebView.HitTestResult hit = view.getHitTestResult();
                return hit == null || hit.getType() != WebView.HitTestResult.EDIT_TEXT_TYPE;
            }
        });
        view.setBackgroundColor(Color.rgb(10, 16, 25));
        root.addView(view, 0);
        WebSettings settings = view.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        view.setWebViewClient(new WebViewClient() {
            @Override public void onPageCommitVisible(WebView w, String url) {
                if (ROOT.equals(url)) root.removeView(loading);
            }
            @Override public boolean shouldOverrideUrlLoading(WebView w, WebResourceRequest request) {
                return true; // Never open arbitrary pages inside this controller.
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView w, WebResourceRequest req) {
                if (req.isForMainFrame() && ROOT.equals(req.getUrl().toString())) {
                    return new WebResourceResponse("text/html", "UTF-8", new ByteArrayInputStream(page));
                }
                return new WebResourceResponse("text/plain", "UTF-8", new ByteArrayInputStream(new byte[0]));
            }
        });
        view.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onJsPrompt(WebView w, String url, String message, String data, JsPromptResult result) {
                result.cancel();
                if (ROOT.equals(url) && "StrafeLink.export".equals(message) && data != null
                        && data.length() <= 32768 && pending == null) {
                    pending = data.getBytes(StandardCharsets.UTF_8);
                    Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT)
                        .addCategory(Intent.CATEGORY_OPENABLE).setType("application/json")
                        .putExtra(Intent.EXTRA_TITLE, "StrafeLink-layout.json");
                    try { startActivityForResult(intent, SAVE); }
                    catch (android.content.ActivityNotFoundException e) { pending = null; notice("File picker unavailable"); }
                }
                return true;
            }
            @Override public boolean onShowFileChooser(WebView w, ValueCallback<Uri[]> callback,
                                                        FileChooserParams params) {
                if (!ROOT.equals(w.getUrl()) || chooser != null) return false;
                chooser = callback;
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT)
                        .addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                try { startActivityForResult(intent, OPEN); }
                catch (android.content.ActivityNotFoundException e) { chooser = null; callback.onReceiveValue(null); }
                return true;
            }
        });
        fullscreen();
        view.loadUrl(ROOT);
    }

    private void notice(String text) {
        Toast.makeText(this, text, Toast.LENGTH_SHORT).show();
    }

    @Override protected void onActivityResult(int req, int code, Intent data) {
        super.onActivityResult(req, code, data);
        Uri uri = code == RESULT_OK && data != null ? data.getData() : null;
        if (uri != null && !"content".equals(uri.getScheme())) uri = null;
        if (req == SAVE && pending != null) {
            if (uri != null) {
                try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
                    if (out == null) throw new IOException();
                    out.write(pending);
                    notice("Layout saved");
                } catch (IOException | SecurityException e) { notice("Could not write layout"); }
            }
            pending = null;
        } else if (req == OPEN && chooser != null) {
            chooser.onReceiveValue(uri == null ? null : new Uri[]{uri});
            chooser = null;
        }
    }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) fullscreen();
    }
    @Override protected void onPause() {
        if (view != null) {
            view.evaluateJavascript("if(typeof clearAll==='function')clearAll()", null);
            view.onPause();
        }
        super.onPause();
    }
    @Override protected void onResume() {
        super.onResume();
        if (view != null) view.onResume();
    }
    @Override protected void onDestroy() {
        if (chooser != null) chooser.onReceiveValue(null);
        if (view != null) {
            ((android.view.ViewGroup)view.getParent()).removeView(view);
            view.destroy();
        }
        super.onDestroy();
    }
}
