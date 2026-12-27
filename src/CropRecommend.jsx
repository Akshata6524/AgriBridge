import React, { useState } from 'react'
import { Field, Grid, FARM, PLACE } from './ui'
import { recommend } from './services'

const record = (user, update, type, title, rows) =>
  update({
    history: [
      {
        id: Date.now(),
        type,
        title,
        date: new Date().toLocaleDateString('en-IN'),
        rows
      },
      ...user.history
    ]
  })

const STEPS = [
  ['Location', ['state', 'district', 'village']],
  ['Farm details', ['land', 'soil', 'irrigation', 'water']],
  ['Cultivation', ['season', 'previous', 'preferred']],
  ['Preferences', ['budget', 'priority']]
]

const ALL = {
  ...Object.fromEntries(
    Object.entries(PLACE).map(([k, l]) => [k, [l]])
  ),
  ...FARM,
  preferred: ['Preferred crop (optional)'],
  budget: ['Budget in â‚¹ (optional)', null, { type: 'number', min: 0 }],
  priority: ['Priority', ['Higher profit', 'Save water', 'Balanced']]
}

export function Recommend({ user, update, db }) {
  const [step, setStep] = useState(-1)
  const [f, setF] = useState({ ...user, ...user.farm })
  const [res, setRes] = useState(null)
  const [busy, setBusy] = useState(false)
  const [saved, setSaved] = useState(false)

  const next = e => {
    e.preventDefault()
    setStep(step + 1)
  }

  const run = () => {
    setBusy(true)
    setTimeout(() => {
      setRes(recommend(f, db))
      setBusy(false)
      setSaved(false)
    }, 600)
  }

  if (step < 0)
    return <>
      <h2>Crop recommendation</h2>
      <p>Answer four short steps to compare crops for your soil, season, water and budget.</p>
      <button className="btn" onClick={() => setStep(0)}>Start</button>
    </>

  if (res)
    return <>
      <h2>Recommended crops</h2>
      <p className="note">
        Illustrative rule-based demo, not a trained AI model.
        Costs and yields are assumed values. Prices are averages
        from the loaded dataset. Trend is a price signal, not measured demand.
      </p>

      <Grid
        rows={res.map(r => ({
          crop: r.crop,
          score: r.score,
          profit: r.profit
        }))}
        cols={['crop', 'score', 'profit']}
      />

      {res.map(r =>
        <details className="card" key={r.crop}>
          <summary>{r.crop}: {r.score}/100</summary>
          <p>
            Soil: {r.soil}. Season: {r.season}. Water need: {r.water}.
            Budget: {r.budget}.<br />
            Average price: {r.price ?? 'no data'} â‚¹/quintal,
            trend {r.trend}.<br />
            Cost â‚¹{r.cost}, revenue â‚¹{r.revenue ?? '-'},
            profit â‚¹{r.profit ?? '-'}.
          </p>
        </details>
      )}

      <button
        className="btn"
        disabled={saved}
        onClick={() => {
          record(user, update, 'Recommendation',
            res[0].crop + ' ranked first', res)
          setSaved(true)
        }}
      >
        {saved ? 'Saved' : 'Save'}
      </button>

      <button onClick={() => print()}>Print / PDF</button>
      <button onClick={() => {
        setRes(null)
        setStep(0)
      }}>Edit inputs</button>
    </>

  return <div className="wizard">
    <h2>{step < 4 ? STEPS[step][0] : 'Review'}</h2>
    <progress max="5" value={step + 1} />

    {step < 4 ?
      <form className="card" key={step} onSubmit={next}>
        {STEPS[step][1].map(k =>
          <Field
            key={k}
            label={ALL[k][0]}
            options={ALL[k][1]}
            {...ALL[k][2]}
            required={!['previous', 'preferred', 'budget'].includes(k)}
            value={f[k]}
            onChange={v => setF({ ...f, [k]: v })}
          />
        )}
        <button className="btn">Continue</button>
      </form>
      :
      <div className="card">
        {STEPS.flatMap(s => s[1]).map(k =>
          <div key={k}>
            {ALL[k][0]}: <b>{f[k] || 'Not given'}</b>
          </div>
        )}
        <button
          className="btn"
          disabled={busy}
          onClick={run}
        >
          {busy ? 'Workingâ€¦' : 'Generate Crop Recommendations'}
        </button>
      </div>
    }

    {step > 0 &&
      <button onClick={() => setStep(step - 1)}>Back</button>
    }
  </div>
}
