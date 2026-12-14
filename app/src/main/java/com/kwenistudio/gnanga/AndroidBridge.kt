package com.kwenistudio.gnanga

import android.app.Activity
import android.content.Intent
import android.webkit.JavascriptInterface

/**
 * Exposé au jeu sous `window.AndroidBridge`. Appelé sur un thread de fond :
 * tout ce qui touche à l'interface repasse sur le thread UI.
 */
class AndroidBridge(private val activity: Activity) {
    private fun ui(block: () -> Unit) = activity.runOnUiThread(block)

    @JavascriptInterface fun platform(): String = "android"

    // ── Partage (WhatsApp, TikTok…) ──
    @JavascriptInterface fun shareText(text: String) = ui {
        val send = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, text)
        }
        runCatching { activity.startActivity(Intent.createChooser(send, activity.getString(R.string.share_title))) }
    }
}
