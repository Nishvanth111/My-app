import { Component, Suspense } from 'react'
import { Canvas, useLoader } from '@react-three/fiber'
import { OrbitControls, Bounds, Grid } from '@react-three/drei'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js'

const loaders = { glb: GLTFLoader, gltf: GLTFLoader, stl: STLLoader, obj: OBJLoader }
const scales = { mm: 0.001, cm: 0.01, m: 1 }

function Model({ url, ext, units, upAxis }) {
  const data = useLoader(loaders[ext], url)
  const gltf = ext === 'glb' || ext === 'gltf'
  return (
    <group scale={gltf ? 1 : scales[units]} rotation={!gltf && upAxis === 'z' ? [-Math.PI / 2, 0, 0] : [0, 0, 0]}>
      {ext === 'stl' ? <mesh geometry={data}><meshStandardMaterial color="#9fb3c8" /></mesh>
        : <primitive object={gltf ? data.scene : data} />}
    </group>
  )
}

class LoadError extends Component {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  render() { return this.state.failed ? <p role="alert">This model could not be loaded. Check the file and its path.</p> : this.props.children }
}

export default function Viewer({ model }) {
  return (
    <div className="viewer">
      <LoadError key={model?.url}>
        <Canvas camera={{ position: [3, 2, 3], near: 0.001 }}>
          <ambientLight intensity={0.8} /><directionalLight position={[5, 8, 5]} intensity={1.5} />
          <Grid infiniteGrid cellSize={0.1} sectionSize={1} fadeDistance={20} />
          <axesHelper args={[1]} />
          <Suspense fallback={null}>
            {model && <Bounds key={model.url + model.units + model.up_axis} fit clip margin={1.4}><Model url={model.url} ext={model.ext} units={model.units} upAxis={model.up_axis} /></Bounds>}
          </Suspense>
          <OrbitControls makeDefault />
        </Canvas>
      </LoadError>
    </div>
  )
}
