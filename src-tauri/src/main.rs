#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::{
    net::TcpStream,
    path::PathBuf,
    process::{Child, Command},
    sync::Mutex,
    thread,
    time::Duration,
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

fn wait_for_backend(child: &mut Child) -> Result<(), Box<dyn std::error::Error>> {
    for _ in 0..80 {
        if TcpStream::connect(("127.0.0.1", 8765)).is_ok() {
            return Ok(());
        }
        if let Some(status) = child.try_wait()? {
            return Err(format!("ClipFlow backend exited during startup: {status}").into());
        }
        thread::sleep(Duration::from_millis(250));
    }
    Err("ClipFlow backend did not become ready within 20 seconds.".into())
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let token = Uuid::new_v4().to_string();
            let mut child = start_backend(app, &token)
                .expect("Could not start the ClipFlow backend. Check the installation and try again.");
            if let Err(error) = wait_for_backend(&mut child) {
                let _ = child.kill();
                let _ = child.wait();
                return Err(error.into());
            }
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
