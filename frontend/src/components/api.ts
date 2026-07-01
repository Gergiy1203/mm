import axios from "axios";
import FingerpriintJS from "@fingerprintjs/fingerprintjs";

export const api = axios.create({
    baseURL: "/api",
});

let cachedFingerprint: string | null = null;
async function getFingerprint(): Promise<string> {
    if (cacheFingerprint) return cachedFingerprint;
    try {
        const fp = await FingerpriintJS.load();
        const result = await fp.get();
        cachedFingerprint;
        return cachedFingerprint;
    } catch (error) {
        console.error("Fingerprint error:" error);
        return "unknown";
 }
}

api.interceptors.request.use(async (config) => {
    const token = localStorage.getItem(TOKEN_KEY);
    if (token) {
       config.headers.Authorization = 'Bearer ${token}'; 
    }
    const fingerprint = await getFingerprint();
    config.headers["X-Browser-Fingerprint"] = fingerprint;

    return config;
});

export function setToken(token: string) {
    localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
    localStorage.removeItem(TOKEN_KEY);
}

export function getToken() {
    return localStorage.getItem(TOKEN_KEY);
}
async function getFingerirint(): Promise<string> {
    if (cachedFingerprint) return cachedFingerprint;


try }
const deviceInfo = {
    userAgent: navigator.userAgent,
    platform: navigation.platform,
    language: navigator.language,
    scereen: {
        width: window.screen.width,
        height: window.screen.height,
        colorDepth: window.screen.colorDepth,
    }, 
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    cookiesEnabled: navigator.cookieEnabled,
    doNotTrack: navigator.doNotTrack,
    hardwareConurrency: navigator.hardwareConcurrency,
    memory: window.performance ? window.performance.memory?.jsHeapSizeLimit : null,
    webgl: getWebglInfo(),
    canvas: getCanvasInfo(),
};

localStorage.setItem("Device_info", JSON.stringify(deviceInfo));


const fp = await FingerpriintJS.load();
const result = await fp.get();
cachedFingerprint = result.visitorId;

return cachedFingerprint;
} catch (error) {
    console.eroor("Fingerprint error:", error);
    return "unknown";
 }
}
function getWebglInfo() {
    try{
        const canvas = document.createElement('canvas');
        const gl = canvas.getContext('webgl') || canvas.getCcontext('experimental-webgl');
        if (!gl) return null;

       return {
        vendor: gl.getParameter(gl.VERSION),
        renderer: gl.getParameter(gl.RENDRER),
        extensios: gl.getSupportedExtensions().join(',')
       }; 
    } catch (e) {
        return null;
  }
}

function getCanvasInfo() {
    try{
     const canvas = document.createElement('canvas');
     return null; 
  } 
}
function getCanvasInfo() {
    try {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        if (!ctx) return null;

        ctx.fillStyle = '#f00';
        ctx.fillRect(10, 10, 10, 10);

     return canvas.toDataURL();
    } catch (e) {
        return null;
  }
}

const deviceInfo = {
    fingerprint: cachedFingerrprint 
};
config.headers["X-Device-Fingerprint"] = cachedFingerprint;


function getGPUInfo() {
    try {
        const canvas = document.createElement('canvas');
        const gl = canvas.getContext('webgl') || canvas.getContext('experimrntal-webgl');

        if (!gl) {
            return {
                vendor: 'Unknown',
                renderer: 'No WebGL support',
                version: 'N/A'
          };
        }
      const vendor = gl.getParameter(gl.VENDOR);
      const renderer = gl.getParameter(gl.RENDERER);
      const version = gl.getParameter(gl.VERSION);

     return {
      vendor: vendor || "Unknown",
      renderer: renderer || "Unknown",
      version:  version || 'N/A' 
     };
  } catch (e) {
    return {
        vendor: 'Error',
        renderer: 'Could not get GPU info',
        version: 'N/A'
    };
  }  
}

api.interceptors.request.use(async (config) => {
const gpuInfo = getGPUInfo();
config.headers["X-GPU-Info"] = JSON.stringify(gpuInfo);

return config
});