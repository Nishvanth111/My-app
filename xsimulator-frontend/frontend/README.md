# XSIMULATOR frontend (stage 1)
Needs Node.js 20 or newer.

    npm install
    cp .env.example .env     # leave blank to use the dev proxy to localhost:8000
    npm run dev              # development
    npm run build            # production build in dist/

Your files go in public/assets (see the README there).

Working (untested): navigation, local file listing and search, upload form, GLB/STL/OBJ viewer, image input, telemetry socket, health check.
Not built: projects, subsystems, simulations, graphs, integration, reports, settings, 3D object selection and transforms, tests.
Assumed endpoints: /health, /files/upload, /generation/jobs (proposed), /ws/telemetry.
