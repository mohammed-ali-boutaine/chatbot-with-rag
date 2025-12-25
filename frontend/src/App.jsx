import { useState } from "react"

function App() {

  const [data,setData] = useState("no data from backend")

  fetch("http://localhost:8000/")
    .then(res => res.json())
    .then(data => setData(data?.message))



  return (
    <>
    <h1 className="text-6xl text-center">
        {data}
    </h1>
    </>
  )
}

export default App
