package com.rawda.app;

import java.nio.FloatBuffer;
import java.nio.LongBuffer;
import java.util.HashMap;
import java.util.Map;

import org.json.JSONArray;
import org.json.JSONObject;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;

/** مدقق التجويد على المعالج مباشرة: the HisnLabs Tajweed v2 model (Apache-2.0) through ONNX Runtime for Android,
 *  with every core, instead of the single-threaded WebAssembly copy in the page. Same input (Whisper log-mel computed
 *  by the page) and the same CTC best-path output as tajweed/worker.js. */
final class TajweedEngine {
    static final String[] PH = {"ء","ب","ت","ث","ج","ح","خ","د","ذ","ر","ز","س","ش","ص","ض","ط","ظ","ع","غ","ف","ق","ك","ل","م","ن","ه","و","ي","ا","ۦ","ۥ","َ","ُ","ِ","۪","ـ","ٲ","ڇ","ں","۾","ۜ","ؙ"};
    static final int SR = 16000, LEAD = 6400;
    final OrtEnvironment env;
    final OrtSession sess;

    TajweedEngine(String modelPath, int threads) throws Exception {
        env = OrtEnvironment.getEnvironment();
        OrtSession.SessionOptions so = new OrtSession.SessionOptions();
        so.setIntraOpNumThreads(Math.max(1, threads));
        so.setOptimizationLevel(OrtSession.SessionOptions.OptLevel.ALL_OPT);
        sess = env.createSession(modelPath, so);
    }

    /** mel: 80 × T row-major; nSamples: the audio length the page analysed (with its silent lead on both sides) */
    String run(float[] mel, int T, int nSamples) throws Exception {
        Map<String, OnnxTensor> in = new HashMap<>();
        try (OnnxTensor m = OnnxTensor.createTensor(env, FloatBuffer.wrap(mel), new long[]{1, 80, T});
             OnnxTensor r = OnnxTensor.createTensor(env, LongBuffer.wrap(new long[]{0}), new long[]{1})) {
            in.put("mel", m); in.put("riwaya", r);
            long t0 = System.currentTimeMillis();
            try (OrtSession.Result res = sess.run(in)) {
                float[][][] lp = (float[][][]) res.get(0).getValue();
                float[][] d = lp[0];
                int Tf = d.length;
                double step = (double) nSamples / SR / Tf;
                StringBuilder heard = new StringBuilder();
                JSONArray probs = new JSONArray(), times = new JSONArray();
                int prev = 0, last = -1;
                for (int t = 0; t < Tf; t++) {
                    int bi = 0; float bv = Float.NEGATIVE_INFINITY;
                    for (int c = 0; c < d[t].length; c++) if (d[t][c] > bv) { bv = d[t][c]; bi = c; }
                    if (bi != 0) {
                        last = t;
                        if (bi != prev) { heard.append(PH[bi - 1]); probs.put(Math.exp(bv)); times.put((t + 0.5) * step - (double) LEAD / SR); }
                    }
                    prev = bi;
                }
                times.put(last >= 0 ? (last + 1) * step - (double) LEAD / SR : 0.0);
                JSONObject o = new JSONObject();
                o.put("heard", heard.toString()); o.put("probs", probs); o.put("times", times); o.put("ms", System.currentTimeMillis() - t0);
                return o.toString();
            }
        }
    }
}
