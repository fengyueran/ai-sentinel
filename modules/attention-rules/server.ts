import { adminHandler } from "@aihot/api/routes/admin-auth";
import { actorOf } from "@aihot/backend/admin/auth";
import { defineServerModule } from "@aihot/backend/modules";
import { attentionEditorial } from "./backend/editorial.ts";
import { loadAttentionSettings, saveAttentionSettings } from "./backend/rules.ts";

export default defineServerModule({
  name: "attention-rules",
  ...attentionEditorial,
  http(app) {
    app.get("/api/admin/attention-rules", adminHandler(async (_req, _reply, admin) => ({
      ...await loadAttentionSettings(), csrf: admin.csrf,
    })));
    app.put("/api/admin/attention-rules", adminHandler(async (req, _reply, admin) =>
      saveAttentionSettings(req.body, actorOf(admin))));
  },
});
