#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::{
    path::PathBuf,
    process::{Child, Command},
    sync::Mutex,
};
use tauri::{Manager, State};
use uuid::Uuid;

struct AppState {
    api_token: String,
    backend: Mutex<Child>,
}

impl Drop for AppState {
    fn drop(&mut self) {
        if let Ok(child) = self.backend.get_mut() {
            let _ = child.kill();
            let _ = child.wait();
        }
    }
}

#[tauri::command]
fn get_api_token(state: State<'_, AppState>) -> String {
    state.api_token.clone()
}

fn start_backend(app: &tauri::App, token: &str) -> Result<Child, Box<dyn std::error::Error>> {
    #[cfg(debug_assertions)]
    {
        let backend_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../backend");
        let script = backend_dir.join("desktop_launcher.py");
        let child = Command::new("python")
            .arg(script)
            .current_dir(&backend_dir)
            .env("CLIPFLOW_API_TOKEN", token)
            .spawn()?;
        return Ok(child);
    }

    #[cfg(not(debug_assertions))]
    {
        let executable = app
            .path()
            .resource_dir()?
            .join("backend")
            .join("clipflow-backend.exe");
        let child = Command::new(executable)
            .env("CLIPFLOW_API_TOKEN", token)
            .spawn()?;
        return Ok(child);
    }
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let token = Uuid::new_v4().to_string();
            let child = start_backend(app, &token)
                .expect("Could not start the ClipFlow backend. Check the installation and try again.");
            app.manage(AppState {
                api_token: token,
                backend: Mutex::new(child),
            });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![get_api_token])
        .run(tauri::generate_context!())
        .expect("error while running ClipFlow");
}
