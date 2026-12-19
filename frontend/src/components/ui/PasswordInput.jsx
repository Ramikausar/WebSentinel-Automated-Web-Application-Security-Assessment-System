import { Eye, EyeOff } from 'lucide-react'
import { useState } from 'react'

import Input from './Input'

/** Password field with an accessible show/hide toggle. */
export default function PasswordInput({ label = 'Password', ...props }) {
  const [visible, setVisible] = useState(false)

  return (
    <Input
      label={label}
      type={visible ? 'text' : 'password'}
      rightElement={
        <button
          type="button"
          onClick={() => setVisible((current) => !current)}
          aria-label={visible ? 'Hide password' : 'Show password'}
          aria-pressed={visible}
          className="flex h-7 w-8 items-center justify-center rounded text-slate-500 hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600"
        >
          {visible ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
        </button>
      }
      {...props}
    />
  )
}
