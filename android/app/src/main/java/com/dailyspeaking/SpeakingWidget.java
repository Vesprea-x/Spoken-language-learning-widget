package com.dailyspeaking;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.HashSet;
import java.util.Set;

public class SpeakingWidget extends AppWidgetProvider {
    private static volatile JSONArray cached;
    static synchronized JSONArray phrases(Context c) {
        if (cached != null) return cached;
        try (InputStream in = c.getAssets().open("phrases.json")) {
            java.util.Scanner scanner = new java.util.Scanner(in, StandardCharsets.UTF_8.name()).useDelimiter("\\A");
            cached = new JSONArray(scanner.hasNext() ? scanner.next() : "[]");
            return cached;
        } catch (Exception e) { throw new IllegalStateException(e); }
    }
    static java.util.List<String> languages(Context c) {
        java.util.LinkedHashSet<String> languages = new java.util.LinkedHashSet<>();
        JSONArray all = phrases(c);
        for (int i = 0; i < all.length(); i++) languages.add(all.optJSONObject(i).optString("language"));
        return new java.util.ArrayList<>(languages);
    }
    static java.util.List<String> categories(Context c) {
        java.util.LinkedHashSet<String> categories = new java.util.LinkedHashSet<>();
        JSONArray all = phrases(c);
        for (int i = 0; i < all.length(); i++) categories.add(all.optJSONObject(i).optString("category"));
        return new java.util.ArrayList<>(categories);
    }
    static JSONObject current(Context c) {
        JSONArray all = phrases(c);
        String language = c.getSharedPreferences("study", 0).getString("language", "en");
        String category = c.getSharedPreferences("study", 0).getString("category", "全部");
        JSONArray list = new JSONArray();
        for (int i = 0; i < all.length(); i++)
            if (language.equals(all.optJSONObject(i).optString("language")) &&
                (category.equals("全部") || category.equals(all.optJSONObject(i).optString("category"))))
                list.put(all.optJSONObject(i));
        if (list.length() == 0) return null;
        Set<String> known = c.getSharedPreferences("study", 0).getStringSet("known", new HashSet<>());
        int start = Math.floorMod(LocalDate.now().toEpochDay(), list.length());
        for (int i = 0; i < list.length(); i++) {
            JSONObject p = list.optJSONObject((start + i) % list.length());
            if (!known.contains(p.optString("id"))) return p;
        }
        return null;
    }
    static void render(Context c, AppWidgetManager manager, int id) {
        JSONObject p = current(c);
        RemoteViews views = new RemoteViews(c.getPackageName(), R.layout.widget);
        views.setTextViewText(R.id.english, p == null ? "All caught up!" : p.optString("text"));
        views.setTextViewText(R.id.chinese, p == null ? "已全部熟悉，请打开应用重置" : p.optString("translation"));
        views.setTextViewText(R.id.skip, p == null ? "打开" : "熟悉");
        Intent open = new Intent(c, MainActivity.class);
        views.setOnClickPendingIntent(R.id.root, PendingIntent.getActivity(c, id, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        Intent menu = new Intent(c, MainActivity.class).setAction("com.dailyspeaking.MENU");
        Intent speak = new Intent(c, MainActivity.class).setAction("com.dailyspeaking.SPEAK");
        views.setOnClickPendingIntent(R.id.widget_menu, PendingIntent.getActivity(c, id, menu, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        views.setOnClickPendingIntent(R.id.widget_speaker, PendingIntent.getActivity(c, id, speak, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        if (p != null) {
            String phraseId = p.optString("id");
            Intent skip = new Intent(c, SpeakingWidget.class).setAction("com.dailyspeaking.KNOWN")
                .setData(Uri.parse("dailyspeaking://known/" + phraseId)).putExtra("id", phraseId);
            views.setOnClickPendingIntent(R.id.skip, PendingIntent.getBroadcast(c, id, skip, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        } else {
            views.setOnClickPendingIntent(R.id.skip, PendingIntent.getActivity(c, id, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        }
        manager.updateAppWidget(id, views);
    }
    static void refresh(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        for (int id : m.getAppWidgetIds(new android.content.ComponentName(c, SpeakingWidget.class))) render(c, m, id);
    }
    @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) render(c, m, id);
    }
    @Override public void onReceive(Context c, Intent intent) {
        super.onReceive(c, intent);
        if ("com.dailyspeaking.KNOWN".equals(intent.getAction())) {
            String id = intent.getStringExtra("id");
            if (id == null) return;
            android.content.SharedPreferences prefs = c.getSharedPreferences("study", 0);
            Set<String> known = new HashSet<>(prefs.getStringSet("known", new HashSet<>()));
            known.add(id);
            prefs.edit().putStringSet("known", known).apply();
            refresh(c);
        }
    }
}
