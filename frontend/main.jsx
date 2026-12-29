import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'

async function api(path, options){
  const response = await fetch('/api/'+path,options)
  if(!response.ok) throw Error('Request failed ('+response.status+'). Check container logs.')
  return response.json()
}
function Shop(){
  const [products,setProducts]=useState([]), [orders,setOrders]=useState([])
  const [item,setItem]=useState(null), [qty,setQty]=useState(1)
  const [busy,setBusy]=useState(false), [message,setMessage]=useState('Loading…')
  useEffect(()=>{
    Promise.all([api('products'),api('orders')]).then(([p,o])=>{
      setProducts(p);setOrders(o);setMessage('')
    }).catch(e=>setMessage(e.message))
  },[])
  async function buy(e){
    e.preventDefault()
    setBusy(true)
    try{
      const result=await api('orders',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({product_id:item.id,quantity:qty})})
      setOrders([{...result,name:item.name,quantity:qty},...orders])
      setMessage('Order #'+result.id+' saved. Refresh to check persistence.')
      setItem(null)
    }catch(error){setMessage(error.message)}finally{setBusy(false)}
  }
  return <main><header>CLOUDOPS 360 / LOCAL SHOP</header><h1>Cricket kit</h1>
    <section>{products.map(p=><article key={p.id}><strong>{p.name}</strong><p>₹{p.price}</p>
      <button disabled={busy} onClick={()=>{setItem(p);setQty(1);setMessage('')}}>Select</button></article>)}</section>
    {item && <aside><form onSubmit={buy}>{item.name} · <label>Qty <input type="number" min="1" max="20" required disabled={busy} value={qty} onChange={e=>setQty(Number(e.target.value))}/></label>{' '}
      <button disabled={busy}>Place demo order · ₹{qty*item.price}</button></form></aside>}
    <div role="status">{message}</div><h2>Recent orders</h2>
    {!orders.length && !message && 'Select a product to create your first test order.'}
    {orders.map(o=><p key={o.id}>#{o.id} · {o.name} × {o.quantity} · ₹{o.total}</p>)}
  </main>
}
createRoot(document.getElementById('root')).render(<Shop/>)
